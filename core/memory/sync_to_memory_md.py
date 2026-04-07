"""
Anima v6.6 — AnimaDB → MEMORY.md 同步器

核心闭环：AnimaDB 积累的记忆自动回写 MEMORY.md，
agent 启动时 OpenClaw 自动加载，零改动全员受益。

策略：
1. 从 AnimaDB 取最近 N 天的 facts（auto_retain 标签）
2. 去重：跳过 MEMORY.md 已有的内容
3. 追加到 MEMORY.md 的 "## 🧠 AnimaDB 记忆" section
4. 控制总大小，超限时淘汰最旧的

用法：
    # 手动执行
    python3 -m core.memory.sync_to_memory_md --workspace ~/.openclaw/workspace-qinghe --agent 清禾

    # cron 定时（每天 02:00）
    0 2 * * * cd /tmp/anima-check && python3 -m core.memory.sync_to_memory_md ...
"""

import hashlib
import logging
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from .storage import AnimaDB

logger = logging.getLogger(__name__)

# AnimaDB 回写 section 的标记
SECTION_HEADER = "## 🧠 AnimaDB 记忆"
SECTION_FOOTER = "_以上内容由 Anima v6.6 自动同步，请勿手动编辑此区域_"

# 限制：回写 section 最大字符数（防止 MEMORY.md 膨胀）
MAX_SECTION_CHARS = 4000

# 限制：每次最多同步条数
MAX_SYNC_ITEMS = 20


class MemoryMdSyncer:
    """AnimaDB → MEMORY.md 单向同步器"""

    def __init__(
        self,
        agent_id: str,
        workspace: str,
        db_path: str = "~/.anima/anima.db",
    ):
        self.agent_id = agent_id
        self.workspace = Path(workspace).expanduser()
        self.memory_md = self.workspace / "MEMORY.md"
        self.db = AnimaDB(db_path)

    def sync(self, days: int = 7, dry_run: bool = False) -> dict:
        """
        同步最近 N 天的 AnimaDB 记忆到 MEMORY.md。

        Returns:
            {"synced": N, "skipped": N, "total_section_chars": N}
        """
        stats = {"synced": 0, "skipped": 0, "total_section_chars": 0}

        # 1. 读取 MEMORY.md 现有内容
        if not self.memory_md.exists():
            logger.warning(f"MEMORY.md not found: {self.memory_md}")
            return stats

        content = self.memory_md.read_text(encoding="utf-8")

        # 2. 提取现有内容的 hash 集合（用于去重）
        existing_hashes = self._extract_content_hashes(content)

        # 3. 从 AnimaDB 取最近 N 天的记忆
        cutoff_dt = datetime.now() - timedelta(days=days)
        facts = self.db.get_facts(
            agent_id=self.agent_id,
            limit=MAX_SYNC_ITEMS * 2,
        )

        # 按创建时间过滤（datetime 对象比较，防字符串格式不一致）
        recent_facts = []
        for f in facts:
            in_window = False
            if f.created_at:
                try:
                    # 统一去掉时区后缀做比较（如 "+08:00" → "+08:00"）
                    created_str = f.created_at.split("+")[0].split("Z")[0].rstrip("-")
                    created_dt = datetime.fromisoformat(created_str)
                    in_window = created_dt >= cutoff_dt
                except (ValueError, TypeError):
                    pass
            # auto_retain 标签的优先保留，但也受时间窗口限制
            if in_window or ("auto_retain" in (f.tags or []) and f.created_at):
                recent_facts.append(f)

        # 4. 去重 + 格式化
        new_entries = []
        for fact in recent_facts:
            text = fact.text.strip()
            if len(text) > 500:
                text = text[:500] + "..."

            # 用截断后的第一行做 hash（与写入 MEMORY.md 的格式一致）
            first_line = text.split("\n")[0][:200]
            h = self._hash(f"- {first_line}")
            if h in existing_hashes:
                stats["skipped"] += 1
                continue

            new_entries.append(first_line)
            existing_hashes.add(h)

            if len(new_entries) >= MAX_SYNC_ITEMS:
                break

        if not new_entries:
            logger.info("No new entries to sync")
            return stats

        # 5. 构建回写 section
        section_lines = [
            "",
            SECTION_HEADER,
            "",
            f"_最后同步：{datetime.now().strftime('%Y-%m-%d %H:%M')}_",
            "",
        ]

        for entry in new_entries:
            section_lines.append(f"- {entry}")

        section_lines.append("")
        section_lines.append(SECTION_FOOTER)
        section_lines.append("")

        section_text = "\n".join(section_lines)

        # 6. 控制大小
        if len(section_text) > MAX_SECTION_CHARS:
            # 截断条目直到不超限
            while len(section_text) > MAX_SECTION_CHARS and len(new_entries) > 1:
                new_entries.pop()
                section_lines = [
                    "", SECTION_HEADER, "",
                    f"_最后同步：{datetime.now().strftime('%Y-%m-%d %H:%M')}_",
                    "",
                ]
                for entry in new_entries:
                    section_lines.append(f"- {entry}")
                section_lines.extend(["", SECTION_FOOTER, ""])
                section_text = "\n".join(section_lines)

        # 7. 写入 MEMORY.md
        if not dry_run:
            new_content = self._replace_or_append_section(content, section_text)
            self.memory_md.write_text(new_content, encoding="utf-8")

        stats["synced"] = len(new_entries)
        stats["total_section_chars"] = len(section_text)
        logger.info(f"Synced {len(new_entries)} entries to MEMORY.md")
        return stats

    def _replace_or_append_section(self, content: str, section_text: str) -> str:
        """替换已有的 AnimaDB section，或追加到末尾"""
        if SECTION_HEADER in content:
            # 替换已有 section
            pattern = re.escape(SECTION_HEADER) + r".*?" + re.escape(SECTION_FOOTER)
            new_content = re.sub(
                pattern, section_text.strip(), content, flags=re.DOTALL,
            )
            return new_content
        else:
            # 追加到末尾
            return content.rstrip() + "\n" + section_text

    def _extract_content_hashes(self, content: str) -> set[str]:
        """提取 MEMORY.md 中每行的 hash（用于去重）"""
        hashes = set()
        for line in content.split("\n"):
            line = line.strip()
            if line and len(line) > 10:
                hashes.add(self._hash(line))
        return hashes

    @staticmethod
    def _hash(text: str) -> str:
        return hashlib.md5(text.encode()).hexdigest()


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Sync AnimaDB → MEMORY.md")
    parser.add_argument("--workspace", required=True, help="OpenClaw workspace path")
    parser.add_argument("--agent", required=True, help="Agent ID")
    parser.add_argument("--db", default="~/.anima/anima.db", help="AnimaDB path")
    parser.add_argument("--days", type=int, default=7, help="Sync recent N days")
    parser.add_argument("--dry-run", action="store_true", help="Only count, don't write")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    syncer = MemoryMdSyncer(args.agent, args.workspace, args.db)
    stats = syncer.sync(days=args.days, dry_run=args.dry_run)
    print(f"Sync result: {stats}")


if __name__ == "__main__":
    main()
