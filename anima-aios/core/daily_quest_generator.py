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
Anima AIOS v6.4.0 - Daily Quest Generator

每日任务自动生成器

根据昨日完成情况识别薄弱维度，智能加权生成每日任务。

Author: 清禾
Date: 2026-04-02
Version: 6.4.0
"""

import json
import random
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

# ─── Constants ────────────────────────────────────────────────────────────────

ANIMA_BASE = Path.home() / ".anima"

QUEST_TEMPLATES = {
    "understanding": [
        {"id": "read_doc", "title": "阅读 1 篇文档", "exp": 5},
        {"id": "write_fact", "title": "记录 1 条知识", "exp": 3},
    ],
    "application": [
        {"id": "use_tool", "title": "使用 1 个工具", "exp": 5},
        {"id": "complete_task", "title": "完成 1 个任务", "exp": 30},
    ],
    "creation": [
        {"id": "create_file", "title": "创建 1 个文件", "exp": 10},
        {"id": "write_code", "title": "编写 100 行代码", "exp": 20},
    ],
    "metacognition": [
        {"id": "self_reflect", "title": "完成自反思", "exp": 15},
        {"id": "review_learnings", "title": "回顾学习记录", "exp": 5},
    ],
    "collaboration": [
        {"id": "share_knowledge", "title": "分享 1 条知识", "exp": 10},
        {"id": "help_peer", "title": "协助同伴", "exp": 15},
    ],
}

ALL_DIMENSIONS = list(QUEST_TEMPLATES.keys())
ICON_MAP = {
    "understanding": "📖",
    "application": "🛠️",
    "creation": "✨",
    "metacognition": "🧠",
    "collaboration": "🤝",
}
CHECK_METHOD_MAP = {
    "read_doc": "count_docs",
    "write_fact": "count_facts",
    "use_tool": "count_tool_uses",
    "complete_task": "count_completed_tasks",
    "create_file": "count_files",
    "write_code": "count_lines",
    "self_reflect": "count_reflections",
    "review_learnings": "count_reviews",
    "share_knowledge": "count_shares",
    "help_peer": "count_helps",
}

# ─── Dataclasses ─────────────────────────────────────────────────────────────


@dataclass
class Quest:
    """每日任务数据结构"""

    id: str
    title: str
    description: str
    dimension: str
    exp_reward: int
    target_count: int = 1
    current_count: int = 0
    check_method: str = "count_facts"
    icon: str = "📋"
    completed: bool = False
    completed_at: Optional[str] = None


# ─── DailyQuestGenerator ─────────────────────────────────────────────────────


class DailyQuestGenerator:
    """每日任务自动生成器"""

    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.base_dir = ANIMA_BASE / agent_name
        self.quests_dir = self.base_dir / "daily_quests"
        self.quests_dir.mkdir(parents=True, exist_ok=True)

    # ── public API ───────────────────────────────────────────────────────────

    def generate_daily_quests(self, agent_name: str, date: str) -> list[Quest]:
        """生成每日任务"""
        yesterday = self._yesterday(date)
        weak_dims = self._identify_weak_dimensions(agent_name, yesterday)
        quests = self._build_quests(weak_dims, date)
        return quests

    def save_quests(self, quests: list[Quest], date: str) -> None:
        """保存任务到 daily_quests/{date}.json"""
        payload = {
            "date": date,
            "agent": self.agent_name,
            "generated_at": datetime.now().isoformat(),
            "quests": [asdict(q) for q in quests],
            "total_exp": sum(q.exp_reward for q in quests),
        }
        path = self.quests_dir / f"{date}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def check_and_generate(self, agent_name: str) -> list[Quest]:
        """检查并生成（如果当天还未生成）"""
        today = datetime.now().strftime("%Y-%m-%d")
        path = self.quests_dir / f"{today}.json"
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            return [Quest(**q) for q in data["quests"]]
        quests = self.generate_daily_quests(agent_name, today)
        self.save_quests(quests, today)
        return quests

    # ── generation helpers ────────────────────────────────────────────────────

    def _identify_weak_dimensions(self, agent_name: str, date: str) -> list[str]:
        """读取昨日完成情况，返回薄弱维度列表（分数最低的维度优先）"""
        yesterday_path = self.quests_dir / f"{date}.json"
        if not yesterday_path.exists():
            return random.sample(ALL_DIMENSIONS, k=min(2, len(ALL_DIMENSIONS)))

        data = json.loads(yesterday_path.read_text(encoding="utf-8"))
        dim_scores: dict[str, float] = {d: 0.0 for d in ALL_DIMENSIONS}

        for q in data.get("quests", []):
            dim = q.get("dimension", "")
            exp = q.get("exp_reward", 0)
            completed = q.get("completed", False)
            if dim in dim_scores:
                dim_scores[dim] += exp if completed else exp * 0.3

        sorted_dims = sorted(dim_scores, key=lambda d: dim_scores[d])
        return sorted_dims[:2]

    def _build_quests(self, weak_dims: list[str], date: str) -> list[Quest]:
        """根据薄弱维度构建 3-5 个任务，总 EXP 50-100"""
        # Phase 1: pick 1 guaranteed quest from weak dims to ensure coverage
        # Phase 2: add diverse quests up to 5 slots, targeting 50-100 total exp
        all_ids: set[str] = set()
        chosen: list[Quest] = []
        total_exp = 0

        # Phase 1: guarantee at least 1 from weak dims (prefer larger exp)
        for dim in weak_dims:
            if len(chosen) >= 3:
                break
            templates = sorted(
                QUEST_TEMPLATES.get(dim, []),
                key=lambda t: t["exp"],
                reverse=True,
            )
            for tpl in templates:
                if tpl["id"] in all_ids:
                    continue
                chosen.append(self._make_quest(tpl, dim))
                all_ids.add(tpl["id"])
                total_exp += tpl["exp"]
                break  # one per dim

        # Phase 2: fill remaining slots (up to 5 total) with best-fit quests
        remaining = 5 - len(chosen)
        pool: list[tuple[str, dict]] = []
        for dim in ALL_DIMENSIONS:
            for tpl in QUEST_TEMPLATES.get(dim, []):
                if tpl["id"] not in all_ids:
                    pool.append((dim, tpl))
        # Sort descending by exp so largest quests fill first (deterministic)
        pool.sort(key=lambda x: x[1]["exp"], reverse=True)

        for dim, tpl in pool:
            if len(chosen) >= 5:
                break
            exp = tpl["exp"]
            # Skip only if already >= 50 and this would exceed 100
            if total_exp >= 50 and total_exp + exp > 100:
                continue
            chosen.append(self._make_quest(tpl, dim))
            all_ids.add(tpl["id"])
            total_exp += exp
            # Stop if we've reached a good range (50-100) with enough quests
            if total_exp >= 50 and len(chosen) >= 3:
                break

        return chosen

    def _make_quest(self, tpl: dict, dim: str) -> Quest:
        """Helper to construct a Quest from a template dict."""
        return Quest(
            id=tpl["id"],
            title=tpl["title"],
            description=self._make_description(tpl["id"], dim),
            dimension=dim,
            exp_reward=tpl["exp"],
            icon=ICON_MAP.get(dim, "📋"),
            check_method=CHECK_METHOD_MAP.get(tpl["id"], "count_facts"),
        )

    @staticmethod
    def _make_description(quest_id: str, dimension: str) -> str:
        desc_map = {
            "read_doc": "阅读并理解 1 篇有价值的文档",
            "write_fact": "记录今天学到的一条知识或经验",
            "use_tool": "使用一个新工具或已有工具的新功能",
            "complete_task": "独立完成 1 个工作任务",
            "create_file": "创建 1 个有意义的文件（代码、文档等）",
            "write_code": "编写至少 100 行有效代码",
            "self_reflect": "完成一次深度自我反思，回顾今日成长",
            "review_learnings": "回顾近期学习记录，巩固记忆",
            "share_knowledge": "向同伴分享 1 条有价值的知识",
            "help_peer": "主动协助团队成员解决问题",
        }
        return desc_map.get(quest_id, f"{dimension} 维度的成长任务")

    @staticmethod
    def _yesterday(date_str: str) -> str:
        """返回 date_str 的前一天日期字符串"""
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return (dt - timedelta(days=1)).strftime("%Y-%m-%d")
