#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Anima-AIOS v6.4.0 - Pattern Tracker

Recurring Pattern Detection 模块
追踪反复出现的问题/模式，用 Recurrence-Count 和 Pattern-Key 量化。
"""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Optional


# ─── 数据结构 ────────────────────────────────────────────────────────────────


@dataclass
class RecurringPattern:
    """Recurring Pattern 数据结构"""
    pattern_key: str
    category: str
    content: str
    recurrence_count: int = 1
    status: str = "active"
    resolution: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        """序列化为字典"""
        d = asdict(self)
        d["created_at"] = self.created_at.isoformat()
        d["updated_at"] = self.updated_at.isoformat()
        return d

    @classmethod
    def from_dict(cls, d: dict) -> "RecurringPattern":
        """从字典反序列化"""
        d = dict(d)
        if isinstance(d.get("created_at"), str):
            d["created_at"] = datetime.fromisoformat(d["created_at"])
        if isinstance(d.get("updated_at"), str):
            d["updated_at"] = datetime.fromisoformat(d["updated_at"])
        return cls(**d)


@dataclass
class LearningEntry:
    """Learning Entry 数据结构（兼容 PromotionEngine）"""
    # 兼容旧测试的字段
    pattern_key: str = ""
    content: str = ""  # 兼容：旧测试用 content
    category: str = ""
    source: str = ""
    # PromotionEngine 需要的字段
    id: str = ""
    summary: str = ""
    details: str = ""
    suggested_action: str = ""
    priority: str = "medium"
    status: str = "pending"
    metadata: dict = field(default_factory=dict)


# ─── PatternTracker ───────────────────────────────────────────────────────────


class PatternTracker:
    """Recurring Pattern 追踪器"""

    def __init__(self, learnings_dir: Path) -> None:
        self.learnings_dir = Path(learnings_dir)
        self.patterns_dir = self.learnings_dir / "patterns"
        self._ensure_dirs()

    def _ensure_dirs(self) -> None:
        """确保目录存在"""
        self.patterns_dir.mkdir(parents=True, exist_ok=True)

    def _index_path(self) -> Path:
        """索引文件路径"""
        return self.patterns_dir / "index.json"

    def _pattern_path(self, pattern_key: str) -> Path:
        """单个 Pattern 文件路径"""
        safe = pattern_key.replace("/", "_").replace("\\", "_")
        return self.patterns_dir / f"{safe}.json"

    def _load_index(self) -> dict:
        """加载索引文件"""
        path = self._index_path()
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"patterns": []}

    def _save_index(self, index: dict) -> None:
        """保存索引文件"""
        path = self._index_path()
        with open(path, "w", encoding="utf-8") as f:
            json.dump(index, f, ensure_ascii=False, indent=2)

    def _load_pattern(self, pattern_key: str) -> Optional[RecurringPattern]:
        """加载单个 Pattern"""
        path = self._pattern_path(pattern_key)
        if not path.exists():
            return None
        with open(path, "r", encoding="utf-8") as f:
            return RecurringPattern.from_dict(json.load(f))

    def _save_pattern(self, pattern: RecurringPattern) -> None:
        """保存单个 Pattern"""
        path = self._pattern_path(pattern.pattern_key)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(pattern.to_dict(), f, ensure_ascii=False, indent=2)

    def _add_to_index(self, pattern_key: str) -> None:
        """添加 Pattern 到索引"""
        index = self._load_index()
        if pattern_key not in index["patterns"]:
            index["patterns"].append(pattern_key)
            self._save_index(index)

    def track_learning(self, entry: LearningEntry) -> Optional[RecurringPattern]:
        """
        追踪新学习条目。

        - 如果有相同 Pattern-Key，更新已有 Pattern
        - 如果没有，创建新 Pattern
        - 返回受影响的 Pattern
        """
        existing = self._load_pattern(entry.pattern_key)

        if existing:
            # 递增 Recurrence-Count
            existing.recurrence_count += 1
            existing.updated_at = datetime.now()
            # 追加到 metadata 的 examples
            examples = existing.metadata.get("examples", [])
            examples.append(entry.content)
            existing.metadata["examples"] = examples[-10:]  # 最多保留10条
            self._save_pattern(existing)
            return existing
        else:
            # 创建新 Pattern
            pattern = RecurringPattern(
                pattern_key=entry.pattern_key,
                category=entry.category,
                content=entry.content,
                recurrence_count=1,
                status="active",
                created_at=datetime.now(),
                updated_at=datetime.now(),
                metadata={"examples": [entry.content], "source": entry.source},
            )
            self._save_pattern(pattern)
            self._add_to_index(entry.pattern_key)
            return pattern

    def get_pattern(self, pattern_key: str) -> Optional[RecurringPattern]:
        """获取指定 Pattern"""
        return self._load_pattern(pattern_key)

    def get_all_patterns(
        self,
        status: Optional[str] = None,
        category: Optional[str] = None,
    ) -> list[RecurringPattern]:
        """获取所有 Pattern，支持按 status / category 过滤"""
        index = self._load_index()
        results = []
        for pk in index.get("patterns", []):
            p = self._load_pattern(pk)
            if p is None:
                continue
            if status is not None and p.status != status:
                continue
            if category is not None and p.category != category:
                continue
            results.append(p)
        return results

    def resolve_pattern(self, pattern_key: str, resolution: str) -> None:
        """标记 Pattern 为已解决"""
        pattern = self._load_pattern(pattern_key)
        if pattern is None:
            raise ValueError(f"Pattern not found: {pattern_key}")
        pattern.status = "resolved"
        pattern.resolution = resolution
        pattern.updated_at = datetime.now()
        self._save_pattern(pattern)

    def should_promote(self, pattern_key: str) -> bool:
        """判断是否应该 Promote（Recurrence-Count >= 3）"""
        pattern = self._load_pattern(pattern_key)
        if pattern is None:
            return False
        return pattern.recurrence_count >= 3
