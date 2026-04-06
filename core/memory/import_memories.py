"""
Anima v6.5 记忆导入工具

将 OpenClaw 现有记忆文件批量导入 AnimaDB。

支持的来源：
1. MEMORY.md — 核心长期记忆（按 ## 章节拆分）
2. memory/*.md — 每日记忆日志（每个文件一条 experience）
3. SOUL.md — Agent 灵魂（按 ## 章节拆分为 belief）

用法：
    python3 -m core.memory.import_memories --workspace ~/.openclaw/workspace-qinghe --agent 清禾
    
    或在代码中：
    from core.memory.import_memories import MemoryImporter
    importer = MemoryImporter("清禾", "~/.openclaw/workspace-qinghe")
    stats = importer.import_all()
"""

import argparse
import logging
import re
from datetime import datetime
from pathlib import Path

from .storage import AnimaDB, MemoryFact, Observation

logger = logging.getLogger(__name__)


class MemoryImporter:
    """OpenClaw 记忆导入器"""

    def __init__(
        self,
        agent_id: str,
        workspace: str,
        db_path: str = "~/.anima/anima.db",
    ):
        self.agent_id = agent_id
        self.workspace = Path(workspace).expanduser()
        self.db = AnimaDB(db_path)

    def import_all(self, dry_run: bool = False) -> dict:
        """
        导入所有来源。

        Args:
            dry_run: True 时只统计不写入

        Returns:
            {"memory_md": N, "daily_logs": N, "soul_md": N, "total": N}
        """
        stats = {"memory_md": 0, "daily_logs": 0, "soul_md": 0, "total": 0}

        # 1. MEMORY.md
        memory_md = self.workspace / "MEMORY.md"
        if memory_md.exists():
            count = self._import_markdown_sections(
                memory_md, fact_type="world", source="MEMORY.md", dry_run=dry_run,
            )
            stats["memory_md"] = count

        # 2. memory/*.md
        memory_dir = self.workspace / "memory"
        if memory_dir.exists():
            count = self._import_daily_logs(memory_dir, dry_run=dry_run)
            stats["daily_logs"] = count

        # 3. SOUL.md
        soul_md = self.workspace / "SOUL.md"
        if soul_md.exists():
            count = self._import_markdown_sections(
                soul_md, fact_type="belief", source="SOUL.md", dry_run=dry_run,
            )
            stats["soul_md"] = count

        stats["total"] = sum(v for v in stats.values() if isinstance(v, int))
        logger.info(f"Import complete: {stats}")
        return stats

    def _import_markdown_sections(
        self,
        filepath: Path,
        fact_type: str,
        source: str,
        dry_run: bool = False,
    ) -> int:
        """按 ## 标题拆分 Markdown，每个 section 一条 fact"""
        content = filepath.read_text(encoding="utf-8")
        sections = self._split_by_headings(content)

        if not sections:
            return 0

        facts = []
        for title, body in sections:
            text = body.strip()
            if not text or len(text) < 10:
                continue

            # 截断过长的 section（单条不超过 2000 字）
            if len(text) > 2000:
                text = text[:2000] + "..."

            facts.append(MemoryFact(
                text=f"[{title}] {text}" if title else text,
                fact_type=fact_type,
                agent_id=self.agent_id,
                source=source,
                tags=[source.replace(".md", "")],
            ))

        if not dry_run and facts:
            self.db.save_facts_batch(facts)

        logger.info(f"Imported {len(facts)} sections from {source}")
        return len(facts)

    def _import_daily_logs(self, memory_dir: Path, dry_run: bool = False) -> int:
        """导入 memory/*.md 每日日志"""
        md_files = sorted(memory_dir.glob("*.md"))
        if not md_files:
            return 0

        facts = []
        for f in md_files:
            content = f.read_text(encoding="utf-8").strip()
            if not content or len(content) < 10:
                continue

            # 从文件名提取日期（2026-03-25.md → 2026-03-25）
            date_match = re.match(r"(\d{4}-\d{2}-\d{2})", f.stem)
            occurred_start = date_match.group(1) if date_match else None

            # 截断过长的日志
            if len(content) > 3000:
                content = content[:3000] + "..."

            facts.append(MemoryFact(
                text=content,
                fact_type="experience",
                agent_id=self.agent_id,
                source=f"memory/{f.name}",
                occurred_start=occurred_start,
                tags=["daily_log"],
            ))

        if not dry_run and facts:
            self.db.save_facts_batch(facts)

        logger.info(f"Imported {len(facts)} daily logs")
        return len(facts)

    @staticmethod
    def _split_by_headings(content: str) -> list[tuple[str, str]]:
        """
        按 ## 标题拆分 Markdown。

        Returns:
            [(title, body), ...]
        """
        sections = []
        current_title = ""
        current_body = []

        for line in content.split("\n"):
            if line.startswith("## "):
                # 保存上一个 section
                if current_body:
                    sections.append((current_title, "\n".join(current_body)))
                current_title = line.lstrip("#").strip()
                current_body = []
            else:
                current_body.append(line)

        # 最后一个 section
        if current_body:
            sections.append((current_title, "\n".join(current_body)))

        return sections


def main():
    parser = argparse.ArgumentParser(description="Import OpenClaw memories into AnimaDB")
    parser.add_argument("--workspace", required=True, help="OpenClaw workspace path")
    parser.add_argument("--agent", required=True, help="Agent ID (e.g. 清禾)")
    parser.add_argument("--db", default="~/.anima/anima.db", help="AnimaDB path")
    parser.add_argument("--dry-run", action="store_true", help="Only count, don't write")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO)
    importer = MemoryImporter(args.agent, args.workspace, args.db)
    stats = importer.import_all(dry_run=args.dry_run)
    print(f"\nImport results: {stats}")


if __name__ == "__main__":
    main()
