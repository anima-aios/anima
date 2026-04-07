"""
Anima v6.6 — MEMORY.md 智能雕琢器

不是简单回写，而是基于 AnimaDB 的全部记忆 + 当前任务优先级，
用 LLM 重新整理 MEMORY.md，保持 agent 对重要任务和最新事件的关注度。

策略：
1. 收集素材：AnimaDB facts + 当前 MEMORY.md + memory/*.md 最近日志
2. LLM 雕琢：按重要性重新组织，淘汰过时内容，突出当前焦点
3. 归档：被淘汰的内容写入 memory/archive/，不丢弃
4. 原子写入：先写临时文件，再 rename

用法：
    python3 -m core.memory.sculpt_memory --workspace ~/.openclaw/workspace-qinghe --agent 清禾
"""

import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Optional

from .storage import AnimaDB
from .memory_engine import LLMInterface

logger = logging.getLogger(__name__)

# MEMORY.md 目标大小（字符）
TARGET_SIZE = 12000
MAX_SIZE = 16000

SCULPT_SYSTEM_PROMPT = """You are a memory curator for an AI agent. Your job is to sculpt the agent's MEMORY.md file.

Rules:
1. Keep it FOCUSED — only the most important, currently-relevant information
2. PRIORITIZE recent events and active tasks over historical records
3. PRESERVE critical identity info (name, role, relationships, security rules)
4. SUMMARIZE old entries — don't keep verbose logs, compress them to key takeaways
5. REMOVE duplicates and outdated information
6. KEEP the existing section structure (## headers) where possible
7. Target size: ~{target_size} characters. Current: {current_size} characters.
8. Output ONLY the new MEMORY.md content, no explanations
9. Write in the SAME LANGUAGE as the original (Chinese if original is Chinese)
10. NEVER remove security rules, identity info, or relationship definitions"""

SCULPT_USER_TEMPLATE = """Here is the agent's current MEMORY.md:

<current_memory>
{current_memory}
</current_memory>

Here are recent memories from AnimaDB (last {days} days):

<recent_memories>
{recent_memories}
</recent_memories>

Here are the most recent daily logs:

<recent_logs>
{recent_logs}
</recent_logs>

Here are OpenClaw Dreaming signals (items the system deemed important enough to promote):

<dreaming_signals>
{dreaming_signals}
</dreaming_signals>

Current date: {current_date}

Please sculpt a new MEMORY.md that:
1. Keeps all identity, security, and relationship sections intact
2. Updates project status to reflect the latest progress
3. Removes outdated task lists and completed items
4. Adds key recent events and decisions from AnimaDB
5. PRIORITIZE items from dreaming_signals — these are system-verified important memories
6. Compresses old growth records into brief summaries
7. Stays under {target_size} characters"""


class MemorySculptor:
    """MEMORY.md 智能雕琢器"""

    def __init__(
        self,
        agent_id: str,
        workspace: str,
        db_path: str = "~/.anima/anima.db",
    ):
        self.agent_id = agent_id
        self.workspace = Path(workspace).expanduser()
        self.memory_md = self.workspace / "MEMORY.md"
        self.archive_dir = self.workspace / "memory" / "archive"
        self.db = AnimaDB(db_path)
        self.llm = LLMInterface()

    def sculpt(self, days: int = 7, dry_run: bool = False) -> dict:
        """
        用 LLM 重新雕琢 MEMORY.md。

        Returns:
            {"status": "ok"|"no_llm"|"error", "old_size": N, "new_size": N, "archived": bool}
        """
        stats = {"status": "error", "old_size": 0, "new_size": 0, "archived": False}

        if not self.memory_md.exists():
            logger.warning("MEMORY.md not found")
            return stats

        # 1. 收集素材
        current_memory = self.memory_md.read_text(encoding="utf-8")
        stats["old_size"] = len(current_memory)

        recent_memories = self._get_recent_memories(days)
        recent_logs = self._get_recent_logs(days=3)
        dreaming_signals = self._get_dreaming_signals()

        # 2. LLM 雕琢
        if self.llm._backend == "none":
            logger.warning("No LLM available, skipping sculpt")
            stats["status"] = "no_llm"
            return stats

        system = SCULPT_SYSTEM_PROMPT.format(
            target_size=TARGET_SIZE,
            current_size=len(current_memory),
        )
        user = SCULPT_USER_TEMPLATE.format(
            current_memory=current_memory[:MAX_SIZE],
            recent_memories=recent_memories[:3000],
            recent_logs=recent_logs[:2000],
            dreaming_signals=dreaming_signals[:2000],
            current_date=datetime.now().strftime("%Y-%m-%d"),
            target_size=TARGET_SIZE,
            days=days,
        )

        try:
            new_memory = self.llm.generate(system, user)
        except Exception as e:
            logger.error(f"LLM sculpt failed: {e}")
            stats["status"] = "error"
            return stats

        if not new_memory or len(new_memory) < 500:
            logger.warning(f"LLM output too short ({len(new_memory or '')} chars), skipping")
            stats["status"] = "error"
            return stats

        # 3. 安全检查：确保关键 section 没被删
        if not self._safety_check(current_memory, new_memory):
            logger.error("Safety check failed: critical sections missing in new output")
            stats["status"] = "error"
            return stats

        stats["new_size"] = len(new_memory)

        if dry_run:
            stats["status"] = "ok"
            return stats

        # 4. 归档旧版本
        self._archive(current_memory)
        stats["archived"] = True

        # 5. 原子写入
        tmp_path = self.memory_md.with_suffix(".tmp")
        tmp_path.write_text(new_memory, encoding="utf-8")
        tmp_path.rename(self.memory_md)

        stats["status"] = "ok"
        logger.info(f"Sculpted MEMORY.md: {stats['old_size']} → {stats['new_size']} chars")
        return stats

    def _get_recent_memories(self, days: int) -> str:
        """从 AnimaDB 获取最近记忆"""
        facts = self.db.get_facts(agent_id=self.agent_id, limit=50)
        lines = []
        for f in facts[:30]:
            text = f.text.replace("\n", " ")[:200]
            lines.append(f"- [{f.fact_type}] {text}")
        return "\n".join(lines)

    def _get_recent_logs(self, days: int = 3) -> str:
        """获取最近几天的 daily log"""
        memory_dir = self.workspace / "memory"
        if not memory_dir.exists():
            return ""

        logs = sorted(memory_dir.glob("*.md"), reverse=True)[:days]
        result = []
        for log in logs:
            content = log.read_text(encoding="utf-8")[:1000]
            result.append(f"### {log.stem}\n{content}")
        return "\n\n".join(result)

    def _get_dreaming_signals(self) -> str:
        """
        读取 OpenClaw Dreaming 信号。

        来源：
        1. DREAMS.md — Dream Diary，包含 Deep Sleep promoted entries
        2. memory/dreaming/deep/ — 可选的 Deep 阶段输出
        
        这些是 OpenClaw 系统认为值得长期记忆的条目，
        sculpt 时应该优先保留。
        """
        signals = []

        # 1. 读 DREAMS.md
        dreams_md = self.workspace / "DREAMS.md"
        if dreams_md.exists():
            try:
                content = dreams_md.read_text(encoding="utf-8")
                # 提取 ## Deep Sleep 块
                deep_match = re.search(
                    r'## Deep Sleep\n(.*?)(?=\n## |\Z)', content, re.DOTALL,
                )
                if deep_match:
                    signals.append("[Deep Sleep promoted entries]")
                    signals.append(deep_match.group(1).strip()[:1000])

                # 提取最近的 diary entries
                diary_lines = []
                for line in content.split("\n"):
                    line = line.strip()
                    if line and not line.startswith("#") and len(line) > 20:
                        diary_lines.append(f"- {line[:200]}")
                if diary_lines:
                    signals.append("[Dream Diary insights]")
                    signals.extend(diary_lines[-10:])  # 最近 10 条
            except Exception as e:
                logger.debug(f"Failed to read DREAMS.md: {e}")

        # 2. 读 memory/dreaming/deep/ 目录
        deep_dir = self.workspace / "memory" / "dreaming" / "deep"
        if deep_dir.exists():
            deep_files = sorted(deep_dir.glob("*.md"), reverse=True)[:3]
            for f in deep_files:
                try:
                    content = f.read_text(encoding="utf-8")[:500]
                    signals.append(f"[Deep {f.stem}] {content}")
                except Exception:
                    pass

        if not signals:
            return "(No dreaming signals available — dreaming may be disabled)"

        return "\n".join(signals)

    def _safety_check(self, old: str, new: str) -> bool:
        """确保关键 section 没被 LLM 删掉（中英双语支持）"""
        # 提取所有 ## 一级标题
        import re
        old_headers = set(re.findall(r'^##\s+(.+)$', old, re.MULTILINE))
        new_headers = set(re.findall(r'^##\s+(.+)$', new, re.MULTILINE))

        # 中英双语关键 section 列表
        critical_aliases = [
            ("安全约定", "Security"),
            ("权限边界", "Permissions"),
            ("基本信息", "Identity"),
        ]

        for cn, en in critical_aliases:
            # 判断旧版是否有这个 section（中文或英文）
            old_has = any(h for h in old_headers if cn in h or en.lower() in h.lower())
            if not old_has:
                continue
            # 判断新版是否保留了这个 section
            new_has = any(h for h in new_headers if cn in h or en.lower() in h.lower())
            if not new_has:
                logger.error(f"Critical section missing: {cn}/{en}")
                return False
        return True

    def _archive(self, content: str):
        """归档旧版本"""
        self.archive_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archive_path = self.archive_dir / f"MEMORY_{timestamp}.md"
        archive_path.write_text(content, encoding="utf-8")

        # 只保留最近 10 个归档
        archives = sorted(self.archive_dir.glob("MEMORY_*.md"))
        for old in archives[:-10]:
            old.unlink()


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Sculpt MEMORY.md with LLM")
    parser.add_argument("--workspace", required=True, help="OpenClaw workspace path")
    parser.add_argument("--agent", required=True, help="Agent ID")
    parser.add_argument("--db", default="~/.anima/anima.db", help="AnimaDB path")
    parser.add_argument("--days", type=int, default=7, help="Recent days to consider")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    sculptor = MemorySculptor(args.agent, args.workspace, args.db)
    stats = sculptor.sculpt(days=args.days, dry_run=args.dry_run)
    print(f"Sculpt result: {stats}")


if __name__ == "__main__":
    main()
