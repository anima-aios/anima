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
Tests for DailyQuestGenerator (v6.4.0)

Author: 清禾
Date: 2026-04-02
"""

import json
import os
import tempfile
import pytest
from datetime import datetime, timedelta
from pathlib import Path

# Ensure module is importable
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "core"))

from daily_quest_generator import (
    DailyQuestGenerator,
    Quest,
    QUEST_TEMPLATES,
    ALL_DIMENSIONS,
    ICON_MAP,
    CHECK_METHOD_MAP,
    ANIMA_BASE,
)


# ─── Fixtures ────────────────────────────────────────────────────────────────

@pytest.fixture
def temp_anima_base(monkeypatch, tmp_path):
    """Replace ~/.anima with a temp dir for isolated testing."""
    monkeypatch.setattr("daily_quest_generator.ANIMA_BASE", tmp_path)
    yield tmp_path


@pytest.fixture
def generator(temp_anima_base):
    return DailyQuestGenerator("test_agent")


# ─── Tests ──────────────────────────────────────────────────────────────────

class TestQuestDataclass:
    """Quest dataclass tests."""

    def test_quest_creation(self):
        q = Quest(
            id="read_doc",
            title="阅读 1 篇文档",
            description="阅读并理解",
            dimension="understanding",
            exp_reward=5,
        )
        assert q.id == "read_doc"
        assert q.title == "阅读 1 篇文档"
        assert q.dimension == "understanding"
        assert q.exp_reward == 5
        assert q.completed is False
        assert q.current_count == 0

    def test_quest_defaults(self):
        q = Quest(id="test", title="Test", description="", dimension="understanding", exp_reward=1)
        assert q.target_count == 1
        assert q.current_count == 0
        assert q.check_method == "count_facts"
        assert q.icon == "📋"
        assert q.completed is False
        assert q.completed_at is None

    def test_quest_completed_field(self):
        q = Quest(
            id="test", title="Test", description="", dimension="understanding",
            exp_reward=1, completed=True, completed_at="2026-04-02T08:00:00"
        )
        assert q.completed is True
        assert q.completed_at == "2026-04-02T08:00:00"


class TestConstants:
    """Module-level constants tests."""

    def test_quest_templates_has_all_dimensions(self):
        for dim in ALL_DIMENSIONS:
            assert dim in QUEST_TEMPLATES
            assert len(QUEST_TEMPLATES[dim]) > 0

    def test_quest_templates_dimensions_count(self):
        assert len(QUEST_TEMPLATES) == 5
        assert "understanding" in QUEST_TEMPLATES
        assert "application" in QUEST_TEMPLATES
        assert "creation" in QUEST_TEMPLATES
        assert "metacognition" in QUEST_TEMPLATES
        assert "collaboration" in QUEST_TEMPLATES

    def test_icons_for_all_dimensions(self):
        for dim in ALL_DIMENSIONS:
            assert dim in ICON_MAP

    def test_check_methods_for_all_quests(self):
        for dim, templates in QUEST_TEMPLATES.items():
            for tpl in templates:
                assert tpl["id"] in CHECK_METHOD_MAP


class TestDailyQuestGeneratorInit:
    """DailyQuestGenerator initialization tests."""

    def test_init_creates_quests_dir(self, temp_anima_base):
        gen = DailyQuestGenerator("alice")
        assert gen.quests_dir == temp_anima_base / "alice" / "daily_quests"
        assert gen.quests_dir.exists()

    def test_agent_name_stored(self, temp_anima_base):
        gen = DailyQuestGenerator("bob")
        assert gen.agent_name == "bob"


class TestGenerateDailyQuests:
    """generate_daily_quests tests."""

    def test_returns_list_of_quests(self, generator):
        quests = generator.generate_daily_quests("test_agent", "2026-04-02")
        assert isinstance(quests, list)
        assert len(quests) >= 3

    def test_quest_count_in_range(self, generator):
        for _ in range(20):
            quests = generator.generate_daily_quests("test_agent", "2026-04-02")
            assert 3 <= len(quests) <= 5, f"Got {len(quests)} quests"

    def test_total_exp_in_range(self, generator):
        for _ in range(30):
            quests = generator.generate_daily_quests("test_agent", "2026-04-02")
            total = sum(q.exp_reward for q in quests)
            assert 50 <= total <= 100, f"Got {total} exp"

    def test_quest_has_required_fields(self, generator):
        quests = generator.generate_daily_quests("test_agent", "2026-04-02")
        for q in quests:
            assert q.id
            assert q.title
            assert q.description
            assert q.dimension in ALL_DIMENSIONS
            assert q.exp_reward > 0
            assert q.icon
            assert q.check_method

    def test_no_duplicate_ids(self, generator):
        quests = generator.generate_daily_quests("test_agent", "2026-04-02")
        ids = [q.id for q in quests]
        assert len(ids) == len(set(ids)), "Duplicate quest IDs found"

    def test_idempotent_generation(self, generator):
        """Same seed/date should produce same count of quests."""
        g1 = generator.generate_daily_quests("test_agent", "2026-04-02")
        g2 = generator.generate_daily_quests("test_agent", "2026-04-02")
        assert len(g1) == len(g2)


class TestSaveQuests:
    """save_quests tests."""

    def test_save_creates_json_file(self, generator, tmp_path):
        quests = generator.generate_daily_quests("test_agent", "2026-04-02")
        generator.save_quests(quests, "2026-04-02")
        path = generator.quests_dir / "2026-04-02.json"
        assert path.exists()

    def test_save_json_format(self, generator, tmp_path):
        quests = generator.generate_daily_quests("test_agent", "2026-04-02")
        generator.save_quests(quests, "2026-04-02")
        path = generator.quests_dir / "2026-04-02.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        assert "date" in data
        assert "quests" in data
        assert "total_exp" in data
        assert data["date"] == "2026-04-02"

    def test_save_roundtrip(self, generator, tmp_path):
        original = generator.generate_daily_quests("test_agent", "2026-04-02")
        generator.save_quests(original, "2026-04-02")
        path = generator.quests_dir / "2026-04-02.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        restored = [Quest(**q) for q in data["quests"]]
        assert len(restored) == len(original)
        assert all(r.id == o.id for r, o in zip(restored, original))


class TestCheckAndGenerate:
    """check_and_generate tests."""

    def test_creates_new_when_none_exist(self, generator, tmp_path):
        quests = generator.check_and_generate("test_agent")
        assert len(quests) >= 3
        today = datetime.now().strftime("%Y-%m-%d")
        path = generator.quests_dir / f"{today}.json"
        assert path.exists()

    def test_reuses_existing_when_exists(self, generator, tmp_path):
        today = datetime.now().strftime("%Y-%m-%d")
        path = generator.quests_dir / f"{today}.json"
        existing_data = {
            "date": today,
            "agent": "test_agent",
            "generated_at": datetime.now().isoformat(),
            "quests": [
                {
                    "id": "read_doc",
                    "title": "阅读 1 篇文档",
                    "description": "test",
                    "dimension": "understanding",
                    "exp_reward": 5,
                    "target_count": 1,
                    "current_count": 0,
                    "check_method": "count_docs",
                    "icon": "📖",
                    "completed": False,
                    "completed_at": None,
                }
            ],
            "total_exp": 5,
        }
        path.write_text(json.dumps(existing_data, ensure_ascii=False), encoding="utf-8")

        quests = generator.check_and_generate("test_agent")
        assert len(quests) == 1
        assert quests[0].id == "read_doc"


class TestYesterdayHelper:
    """_yesterday static method tests."""

    def test_yesterday_basic(self):
        result = DailyQuestGenerator._yesterday("2026-04-02")
        assert result == "2026-04-01"

    def test_yesterday_month_boundary(self):
        result = DailyQuestGenerator._yesterday("2026-04-01")
        assert result == "2026-03-31"

    def test_yesterday_year_boundary(self):
        result = DailyQuestGenerator._yesterday("2026-01-01")
        assert result == "2025-12-31"


class TestBuildQuests:
    """_build_quests internal logic tests."""

    def test_build_quests_respects_exp_limit(self, generator):
        for _ in range(10):
            quests = generator._build_quests(["understanding"], "2026-04-02")
            total = sum(q.exp_reward for q in quests)
            assert total <= 100

    def test_build_quests_min_count(self, generator):
        quests = generator._build_quests(["collaboration"], "2026-04-02")
        assert len(quests) >= 3


class TestWeakDimensionIdentification:
    """_identify_weak_dimensions tests."""

    def test_no_yesterday_file_returns_random(self, generator, tmp_path):
        dims = generator._identify_weak_dimensions("test_agent", "2020-01-01")
        assert isinstance(dims, list)
        assert len(dims) == 2
        assert all(d in ALL_DIMENSIONS for d in dims)

    def test_with_yesterday_data_prefers_weak(self, generator, tmp_path):
        yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
        path = generator.quests_dir / f"{yesterday}.json"
        # Set up quests where creation is clearly weak (incomplete, low score)
        # and understanding is strong (completed, high score)
        data = {
            "date": yesterday,
            "agent": "test_agent",
            "generated_at": datetime.now().isoformat(),
            "quests": [
                {
                    "id": "read_doc",
                    "title": "阅读",
                    "description": "d",
                    "dimension": "understanding",
                    "exp_reward": 30,
                    "completed": True,
                },
                {
                    "id": "write_code",
                    "title": "写代码",
                    "description": "d",
                    "dimension": "creation",
                    "exp_reward": 20,
                    "completed": False,
                },
                {
                    "id": "use_tool",
                    "title": "用工具",
                    "description": "d",
                    "dimension": "application",
                    "exp_reward": 5,
                    "completed": True,
                },
                {
                    "id": "self_reflect",
                    "title": "反思",
                    "description": "d",
                    "dimension": "metacognition",
                    "exp_reward": 15,
                    "completed": True,
                },
                {
                    "id": "share_knowledge",
                    "title": "分享",
                    "description": "d",
                    "dimension": "collaboration",
                    "exp_reward": 10,
                    "completed": True,
                },
            ],
            "total_exp": 80,
        }
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

        weak = generator._identify_weak_dimensions("test_agent", yesterday)
        # creation is the only incomplete one with lowest score
        assert "creation" in weak
        assert "understanding" not in weak


class TestMakeDescription:
    """_make_description static method tests."""

    def test_all_known_ids_mapped(self):
        for dim, templates in QUEST_TEMPLATES.items():
            for tpl in templates:
                desc = DailyQuestGenerator._make_description(tpl["id"], dim)
                assert desc
                assert len(desc) > 5

    def test_unknown_id_fallback(self):
        desc = DailyQuestGenerator._make_description("unknown_id", "creation")
        assert "creation" in desc


# ─── Run ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
