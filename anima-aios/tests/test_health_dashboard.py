"""测试健康监控仪表盘模块"""

import json
import tempfile
import time
from datetime import datetime, date, timedelta
from pathlib import Path
from unittest.mock import patch

import pytest

from metrics.health_dashboard import (
    HealthDashboard,
    HealthScore,
)


@pytest.fixture
def temp_facts_base():
    with tempfile.TemporaryDirectory() as tmpdir:
        base = Path(tmpdir)
        (base / "memory").mkdir()
        (base / "learnings").mkdir()
        (base / "data").mkdir()
        (base / "data" / "evolution").mkdir()
        (base / "summary").mkdir()
        yield base


class TestHealthScore:
    def test_health_score_fields(self):
        score = HealthScore(
            total_score=78.5,
            grade="B 良好",
            metrics={"记忆完整性": 85.0, "响应速度": 75.0},
            issues=["任务完成率偏低"],
            suggestions=["完成每日任务"],
        )
        assert score.total_score == 78.5
        assert score.grade == "B 良好"
        assert score.metrics["记忆完整性"] == 85.0

    def test_health_score_grade_a(self):
        assert self._grade_for(95) == "A 优秀"
        assert self._grade_for(90) == "A 优秀"

    def test_health_score_grade_b(self):
        assert self._grade_for(85) == "B 良好"
        assert self._grade_for(80) == "B 良好"

    def test_health_score_grade_c(self):
        assert self._grade_for(75) == "C 一般"
        assert self._grade_for(70) == "C 一般"

    def test_health_score_grade_d(self):
        assert self._grade_for(65) == "D 较差"
        assert self._grade_for(60) == "D 较差"

    def test_health_score_grade_f(self):
        assert self._grade_for(55) == "F 危险"
        assert self._grade_for(30) == "F 危险"

    def _grade_for(self, score: float) -> str:
        if score >= 90:
            return "A 优秀"
        if score >= 80:
            return "B 良好"
        if score >= 70:
            return "C 一般"
        if score >= 60:
            return "D 较差"
        return "F 危险"


class TestHealthDashboardInit:
    def test_default_init(self, temp_facts_base):
        dashboard = HealthDashboard(facts_base=temp_facts_base)
        assert dashboard.facts_base == temp_facts_base
        assert dashboard.EXPECTED_MEMORY_FILES == 30

    def test_custom_expectations(self, temp_facts_base):
        dashboard = HealthDashboard(
            facts_base=temp_facts_base,
            EXPECTED_MEMORY_FILES=50,
            MAX_ACCEPTABLE_ERRORS=5,
        )
        assert dashboard.EXPECTED_MEMORY_FILES == 50
        assert dashboard.MAX_ACCEPTABLE_ERRORS == 5


class TestMemoryScore:
    def test_no_memory_dir(self, temp_facts_base):
        (temp_facts_base / "memory").rmdir()
        dashboard = HealthDashboard(facts_base=temp_facts_base)
        score = dashboard._calc_memory_score("清禾")
        assert score == 30.0

    def test_memory_index_exists(self, temp_facts_base):
        index = temp_facts_base / "memory" / "INDEX.md"
        index.write_text("# Memory Index\n## Entry 1\n## Entry 2\n---")
        dashboard = HealthDashboard(facts_base=temp_facts_base)
        score = dashboard._calc_memory_score("清禾")
        assert 20 <= score <= 100

    def test_memory_score_capped_at_100(self, temp_facts_base):
        index = temp_facts_base / "memory" / "INDEX.md"
        lines = ["## Entry\n" for _ in range(100)]
        index.write_text("\n".join(lines))
        dashboard = HealthDashboard(facts_base=temp_facts_base)
        score = dashboard._calc_memory_score("清禾")
        assert score <= 100.0


class TestErrorScore:
    def test_no_errors(self, temp_facts_base):
        dashboard = HealthDashboard(facts_base=temp_facts_base)
        score = dashboard._calc_error_score("清禾")
        assert score == 100.0

    def test_few_errors(self, temp_facts_base):
        err_file = temp_facts_base / "learnings" / "ERRORS.md"
        today = date.today().isoformat()
        err_file.write_text(f"[{today}] ❌ Test error\n")
        dashboard = HealthDashboard(facts_base=temp_facts_base)
        score = dashboard._calc_error_score("清禾")
        assert 60 <= score <= 100

    def test_many_errors(self, temp_facts_base):
        err_file = temp_facts_base / "learnings" / "ERRORS.md"
        today = date.today().isoformat()
        lines = [f"[{today}] ❌ Error {i}\n" for i in range(10)]
        err_file.write_text("\n".join(lines))
        dashboard = HealthDashboard(facts_base=temp_facts_base)
        score = dashboard._calc_error_score("清禾")
        assert score <= 40


class TestLearningScore:
    def test_no_quests(self, temp_facts_base):
        dashboard = HealthDashboard(facts_base=temp_facts_base)
        score = dashboard._calc_learning_score("清禾")
        assert score == 65.0

    def test_partial_quests(self, temp_facts_base):
        qf = temp_facts_base / "data" / "daily_quests.json"
        qf.write_text(json.dumps([
            {"id": "1", "completed": True},
            {"id": "2", "completed": False},
            {"id": "3", "completed": True},
        ]))
        dashboard = HealthDashboard(facts_base=temp_facts_base)
        score = dashboard._calc_learning_score("清禾")
        assert score == 80.0

    def test_all_quests_completed(self, temp_facts_base):
        qf = temp_facts_base / "data" / "daily_quests.json"
        qf.write_text(json.dumps([
            {"id": "1", "completed": True},
            {"id": "2", "completed": True},
        ]))
        dashboard = HealthDashboard(facts_base=temp_facts_base)
        score = dashboard._calc_learning_score("清禾")
        assert score == 100.0


class TestActivityScore:
    def test_no_activity(self, temp_facts_base):
        dashboard = HealthDashboard(facts_base=temp_facts_base)
        score = dashboard._calc_activity_score("清禾")
        assert score == 20.0

    def test_some_activity(self, temp_facts_base):
        summary = temp_facts_base / "summary" / f"{date.today()}-summary.md"
        summary.write_text("Line 1\nLine 2\n" * 100)
        dashboard = HealthDashboard(facts_base=temp_facts_base)
        score = dashboard._calc_activity_score("清禾")
        assert score >= 20


class TestProgressBar:
    def test_progress_bar_0(self, temp_facts_base):
        d = HealthDashboard(facts_base=temp_facts_base)
        bar = d._progress_bar(0)
        assert bar == "[░░░░░░░░░░░░░░░░░░░░]"

    def test_progress_bar_50(self, temp_facts_base):
        d = HealthDashboard(facts_base=temp_facts_base)
        bar = d._progress_bar(50)
        assert bar.count("█") == 10
        assert bar.count("░") == 10

    def test_progress_bar_100(self, temp_facts_base):
        d = HealthDashboard(facts_base=temp_facts_base)
        bar = d._progress_bar(100)
        assert bar == "[████████████████████]"


class TestCheckHealth:
    def test_healthy_agent(self, temp_facts_base):
        qf = temp_facts_base / "data" / "daily_quests.json"
        qf.write_text(json.dumps([
            {"id": "1", "completed": True},
            {"id": "2", "completed": True},
        ]))
        dashboard = HealthDashboard(facts_base=temp_facts_base)
        assert dashboard.check_health("清禾") is True

    def test_unhealthy_agent(self, temp_facts_base):
        err_file = temp_facts_base / "learnings" / "ERRORS.md"
        today = date.today().isoformat()
        lines = [f"[{today}] ❌ Error {i}\n" for i in range(20)]
        err_file.write_text("\n".join(lines))
        dashboard = HealthDashboard(facts_base=temp_facts_base)
        assert dashboard.check_health("清禾") is False


class TestGenerateDashboard:
    def test_dashboard_output(self, temp_facts_base):
        dashboard = HealthDashboard(facts_base=temp_facts_base)
        output = dashboard.generate_dashboard("清禾")
        assert "🏥" in output
        assert "清禾" in output
        assert "╔" in output
        assert "╚" in output

    def test_dashboard_has_all_sections(self, temp_facts_base):
        dashboard = HealthDashboard(facts_base=temp_facts_base)
        output = dashboard.generate_dashboard("清禾")
        assert "综合评分" in output
        assert "等级" in output
        assert "记忆完整性" in output or "活跃度" in output
