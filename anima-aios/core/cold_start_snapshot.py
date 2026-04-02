#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright 2026 Anima-AIOS Contributors
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""
ColdStartSnapshot — Cold Boot Snapshot Generator
=================================================

Generates compressed startup context snapshots (<1200 tokens) for fast
cold boot, targeting 50%+ token reduction vs raw context injection.

Snapshot composition (target <1200 tokens total):
  ├── SOUL.md summary (key behavioral rules, <500 tokens)
  ├── Recent 3 key memories (<300 tokens)
  ├── Current in-progress tasks (<200 tokens)
  ├── Pending learning reminders (<100 tokens)
  └── Quick command reference (<100 tokens)

File layout:
  ~/.anima/snapshots/{agent_name}/cold_start.json

Author: 清禾 (Anima AIOS v6.4.0)
"""

from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Data Structures
# ---------------------------------------------------------------------------

SNAPSHOT_VERSION = "1.0"


@dataclass
class Snapshot:
    """Cold-start snapshot data structure."""
    content: str
    token_count: int
    generated_at: datetime
    sources: list[str]
    version: str = SNAPSHOT_VERSION


# ---------------------------------------------------------------------------
# Token Estimation
# ---------------------------------------------------------------------------

CHARS_PER_TOKEN_EN = 4
CHARS_PER_TOKEN_ZH = 2


def estimate_tokens(text: str) -> int:
    """Estimate token count using char-based heuristic (no external deps)."""
    if not text:
        return 0
    zh_chars = len(re.findall(r"[\u4e00-\u9fff]", text))
    en_chars = len(text) - zh_chars
    return max(1, int(zh_chars / CHARS_PER_TOKEN_ZH + en_chars / CHARS_PER_TOKEN_EN))


# ---------------------------------------------------------------------------
# Content Extractors
# ---------------------------------------------------------------------------

def _read_file_optional(path: Path) -> Optional[str]:
    """Read file if it exists, return None on error."""
    try:
        if path.is_file():
            return path.read_text(encoding="utf-8")
    except (OSError, IOError, UnicodeDecodeError) as e:
        logger.debug("Could not read %s: %s", path, e)
    return None


def _extract_soul_summary(soul_text: str, max_tokens: int = 450) -> str:
    """
    Extract key behavioral rules from SOUL.md.
    Keeps section headers and principle bullets, drops long prose.
    """
    if not soul_text:
        return "（无 SOUL.md）"

    lines = soul_text.splitlines()
    kept: list[str] = []
    current_section = ""
    section_tokens = 0
    target_tokens = max_tokens

    for raw_line in lines:
        line = raw_line.strip()
        if not line or line.startswith("<!--"):
            continue

        # Section header — start fresh
        if re.match(r"^#{1,3}\s+\S", line):
            current_section = line
            kept.append(line)
            section_tokens = estimate_tokens(line)
            continue

        # Bullet / numbered rule lines — high value, always keep
        if re.match(r"^[-*+]\s+\S", line) or re.match(r"^\d+\.\s+\S", line):
            line_tokens = estimate_tokens(line)
            if section_tokens + line_tokens <= target_tokens:
                kept.append(line)
                section_tokens += line_tokens
            continue

        # Normal prose — keep first sentence only if within budget
        if line and section_tokens < target_tokens * 0.8:
            first_sent = re.split(r"[。！？.!?]", line)[0].strip()
            if len(first_sent) > 5:
                if section_tokens + estimate_tokens(first_sent) <= target_tokens:
                    kept.append(first_sent)
                    section_tokens += estimate_tokens(first_sent)

    result = "\n".join(kept)
    # Fallback if everything was filtered out
    if not result.strip():
        return soul_text[:500]
    return result


def _extract_recent_memories(facts_dir: Path, max_tokens: int = 280) -> str:
    """Extract the 3 most recent key memories from facts directory."""
    if not facts_dir.is_dir():
        return "（无记忆文件）"

    memory_files: list[tuple[datetime, Path]] = []
    for ext in ("*.md", "*.txt", "*.json"):
        for f in facts_dir.glob(ext):
            try:
                mtime = datetime.fromtimestamp(f.stat().st_mtime, tz=timezone.utc)
                memory_files.append((mtime, f))
            except OSError:
                continue

    memory_files.sort(key=lambda x: x[0], reverse=True)
    recent = memory_files[:3]

    chunks: list[str] = []
    total_tokens = 0

    for _, fpath in recent:
        raw = _read_file_optional(fpath)
        if not raw:
            continue
        # Strip frontmatter and comments
        content = re.sub(r"^---[\s\S]*?---\n", "", raw)
        content = re.sub(r"<!--[\s\S]*?-->", "", content)
        content = re.sub(r"^\s*#.*\n", "", content, flags=re.M)  # drop headings
        content = re.sub(r"\n{3,}", "\n\n", content).strip()
        if not content:
            continue
        # Truncate to budget
        for i in range(0, len(content), 200):
            segment = content[i : i + 200]
            seg_tokens = estimate_tokens(segment)
            if total_tokens + seg_tokens <= max_tokens:
                chunks.append(segment)
                total_tokens += seg_tokens
                break

    return "\n".join(chunks) if chunks else "（无近期记忆）"


def _extract_active_tasks(quests_dir: Path, max_tokens: int = 180) -> str:
    """Extract currently in-progress tasks from quests directory."""
    if not quests_dir.is_dir():
        return "（无任务目录）"

    active: list[str] = []
    total_tokens = 0

    for qfile in sorted(quests_dir.glob("*.json")):
        raw = _read_file_optional(qfile)
        if not raw:
            continue
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            continue

        quests = data.get("quests", []) if isinstance(data, dict) else data
        if not isinstance(quests, list):
            quests = []

        for q in quests:
            if isinstance(q, dict) and not q.get("completed", False):
                title = q.get("title", q.get("id", ""))
                dim = q.get("dimension", "")
                line = f"- [{dim}] {title}" if dim else f"- {title}"
                line_tokens = estimate_tokens(line)
                if total_tokens + line_tokens <= max_tokens:
                    active.append(line)
                    total_tokens += line_tokens

    return "\n".join(active) if active else "（无进行中任务）"


def _extract_learning_reminders(learnings_dir: Path, max_tokens: int = 90) -> str:
    """Extract pending learning reminders."""
    reminder_files = ["LEARNINGS.md", "REMINDERS.md", "FEATURE_REQUESTS.md"]
    chunks: list[str] = []
    total_tokens = 0

    for fname in reminder_files:
        fpath = learnings_dir / fname
        raw = _read_file_optional(fpath)
        if not raw:
            continue
        # Extract pending items
        lines = raw.splitlines()
        for line in lines:
            line = line.strip()
            if not line:
                continue
            # Look for pending/critical items marked with [!] or [P]
            if re.search(r"\[!\]|\[P\]|pending|critical", line, re.I):
                line_tokens = estimate_tokens(line)
                if total_tokens + line_tokens <= max_tokens:
                    chunks.append(line)
                    total_tokens += line_tokens

    return "\n".join(chunks[:5]) if chunks else "（无待处理学习提醒）"


def _build_command_ref(agent_name: str) -> str:
    """Build quick command reference for the agent."""
    lines = [
        "## 快捷命令",
        f"- `/start` — 启动 {agent_name}",
        "- `/status` — 查看状态",
        "- `/memory` — 检索记忆",
        "- `/quest` — 查看任务",
        "- `/learn` — 学习新内容",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main Class
# ---------------------------------------------------------------------------


class ColdStartSnapshot:
    """
    Cold-start snapshot generator.

    Generates compressed startup context snapshots (<1200 tokens) by
    aggregating and summarising key files from the agent's facts base.

    Args:
        facts_base: Root directory of agent data (default: ~/.anima)
    """

    def __init__(self, facts_base: str | Path = "~/.anima") -> None:
        self.facts_base = Path(facts_base).expanduser().resolve()
        self._cache: dict[str, Snapshot] = {}

    # ------------------------------------------------------------------
    # Path helpers
    # ------------------------------------------------------------------

    def _agent_dir(self, agent_name: str) -> Path:
        """Return the agent's root directory inside facts_base."""
        return self.facts_base / agent_name

    def _snapshot_path(self, agent_name: str) -> Path:
        """Return path to the snapshot JSON file."""
        return self.facts_base / "snapshots" / agent_name / "cold_start.json"

    # ------------------------------------------------------------------
    # Snapshot generation
    # ------------------------------------------------------------------

    def _collect_sources(self, agent_name: str) -> list[str]:
        """Return list of source files used in the snapshot."""
        adir = self._agent_dir(agent_name)
        sources: list[str] = []
        soul = adir / "SOUL.md"
        if soul.is_file():
            sources.append(str(soul))
        facts = adir / "facts"
        if facts.is_dir():
            for f in facts.iterdir():
                if f.is_file() and f.suffix in (".md", ".txt", ".json"):
                    sources.append(str(f))
        quests = adir / "quests"
        if quests.is_dir():
            for f in quests.glob("*.json"):
                sources.append(str(f))
        return sources

    def generate_snapshot(self, agent_name: str) -> Snapshot:
        """
        Generate a new cold-start snapshot for the agent.

        Reads SOUL.md, recent memories, active tasks, learning reminders,
        and assembles them into a compressed context (<1200 tokens).

        Returns:
            Snapshot with content, token_count, generated_at, sources, version
        """
        adir = self._agent_dir(agent_name)
        adir.mkdir(parents=True, exist_ok=True)

        soul_text = _read_file_optional(adir / "SOUL.md") or ""
        soul_summary = _extract_soul_summary(soul_text, max_tokens=450)

        facts_dir = adir / "facts"
        memories = _extract_recent_memories(facts_dir, max_tokens=280)

        quests_dir = adir / "quests"
        tasks = _extract_active_tasks(quests_dir, max_tokens=180)

        learnings_dir = self.facts_base / "learnings"
        reminders = _extract_learning_reminders(learnings_dir, max_tokens=90)

        cmd_ref = _build_command_ref(agent_name)

        sections = [
            ("## SOUL.md 行为准则", soul_summary),
            ("## 近期关键记忆", memories),
            ("## 进行中的任务", tasks),
            ("## 待处理学习提醒", reminders),
            (cmd_ref, ""),  # already formatted as markdown
        ]

        parts: list[str] = []
        for title, body in sections:
            if body and body not in ("（无）", "（无相关记录）"):
                parts.append(f"{title}\n{body}")

        content = "\n\n".join(parts)
        token_count = estimate_tokens(content)
        sources = self._collect_sources(agent_name)

        snapshot = Snapshot(
            content=content,
            token_count=token_count,
            generated_at=datetime.now(timezone.utc),
            sources=sources,
            version=SNAPSHOT_VERSION,
        )

        self._save(snapshot, agent_name)
        self._cache[agent_name] = snapshot
        return snapshot

    # ------------------------------------------------------------------
    # Snapshot persistence
    # ------------------------------------------------------------------

    def _save(self, snapshot: Snapshot, agent_name: str) -> None:
        """Serialise snapshot to JSON file."""
        path = self._snapshot_path(agent_name)
        path.parent.mkdir(parents=True, exist_ok=True)
        data = asdict(snapshot)
        data["generated_at"] = snapshot.generated_at.isoformat()
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def _load(self, agent_name: str) -> Optional[Snapshot]:
        """Deserialise snapshot from JSON file."""
        path = self._snapshot_path(agent_name)
        if not path.is_file():
            return None
        try:
            raw = path.read_text(encoding="utf-8")
            data = json.loads(raw)
            data["generated_at"] = datetime.fromisoformat(data["generated_at"])
            return Snapshot(**data)
        except (json.JSONDecodeError, KeyError, TypeError, OSError) as e:
            logger.warning("Failed to load snapshot for %s: %s", agent_name, e)
            return None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def update_snapshot(self, agent_name: str, force: bool = False) -> None:
        """
        Update the snapshot if source files have changed or force=True.

        Args:
            agent_name: Agent name
            force: If True, always regenerate. If False, only regenerate
                   when source files have changed since last generation.
        """
        if force:
            self.generate_snapshot(agent_name)
            return

        # Incremental: check mtime of sources vs snapshot mtime
        snap_path = self._snapshot_path(agent_name)
        if not snap_path.is_file():
            self.generate_snapshot(agent_name)
            return

        try:
            snap_mtime = snap_path.stat().st_mtime
        except OSError:
            self.generate_snapshot(agent_name)
            return

        sources = self._collect_sources(agent_name)
        for src in sources:
            try:
                if Path(src).stat().st_mtime > snap_mtime:
                    self.generate_snapshot(agent_name)
                    return
            except OSError:
                continue

    def get_snapshot(self, agent_name: str) -> Optional[Snapshot]:
        """
        Get the cached or persisted snapshot for an agent.

        Returns None if no snapshot exists.
        """
        if agent_name in self._cache:
            return self._cache[agent_name]
        snapshot = self._load(agent_name)
        if snapshot:
            self._cache[agent_name] = snapshot
        return snapshot

    def invalidate(self, agent_name: str) -> None:
        """
        Invalidate (delete) the cached and persisted snapshot.

        Next call to get_snapshot() or update_snapshot() will generate
        a fresh snapshot.
        """
        self._cache.pop(agent_name, None)
        path = self._snapshot_path(agent_name)
        try:
            if path.is_file():
                path.unlink()
        except OSError as e:
            logger.warning("Failed to delete snapshot for %s: %s", agent_name, e)
