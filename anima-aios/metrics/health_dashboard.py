"""
健康监控仪表盘

实时显示 Agent 健康状态（0-100 分），5 个维度综合评估。
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from pathlib import Path
from typing import Optional


@dataclass
class HealthScore:
    """健康分数"""
    total_score: float
    grade: str
    metrics: dict
    issues: list[str]
    suggestions: list[str]


class HealthDashboard:
    """健康监控仪表盘"""

    # 预期值（用于计算完整性）
    EXPECTED_MEMORY_FILES = 30
    EXPECTED_DAILY_QUESTS = 3
    MAX_ACCEPTABLE_ERRORS = 3
    MIN_ACCEPTABLE_OPERATIONS = 10

    def __init__(self, facts_base: Path):
        self.facts_base = facts_base

    def calculate_health_score(self, agent_name: str) -> HealthScore:
        """计算健康分数"""
        memory_score = self._calc_memory_score(agent_name)
        speed_score = self._calc_speed_score(agent_name)
        error_score = self._calc_error_score(agent_name)
        learning_score = self._calc_learning_score(agent_name)
        activity_score = self._calc_activity_score(agent_name)

        metrics = {
            "记忆完整性": memory_score,
            "响应速度": speed_score,
            "错误率": error_score,
            "学习进度": learning_score,
            "活跃度": activity_score,
        }

        weights = {
            "记忆完整性": 0.25,
            "响应速度": 0.20,
            "错误率": 0.25,
            "学习进度": 0.15,
            "活跃度": 0.15,
        }

        total = sum(metrics[k] * weights[k] for k in metrics)
        total = round(total, 1)
        grade = self._score_to_grade(total)
        issues, suggestions = self._generate_advice(metrics)

        return HealthScore(
            total_score=total,
            grade=grade,
            metrics={k: round(v, 1) for k, v in metrics.items()},
            issues=issues,
            suggestions=suggestions,
        )

    def _calc_memory_score(self, agent_name: str) -> float:
        memory_dir = self.facts_base / "memory"
        if not memory_dir.exists():
            return 30.0
        index_file = memory_dir / "INDEX.md"
        count = 5
        if index_file.exists():
            text = index_file.read_text()
            count = max(count, text.count("\n## ") + text.count("---"))
        ratio = min(count / self.EXPECTED_MEMORY_FILES, 1.0)
        return round(20 + ratio * 80, 1)

    def _calc_speed_score(self, agent_name: str) -> float:
        data_dir = self.facts_base / "data" / "evolution"
        if not data_dir.exists():
            return 70.0
        today = date.today()
        times: list[float] = []
        for f in data_dir.glob("*.json"):
            try:
                mtime = datetime.fromtimestamp(f.stat().st_mtime).date()
                if mtime == today:
                    content = json.loads(f.read_text())
                    if "avg_response_ms" in content:
                        times.append(float(content["avg_response_ms"]))
            except Exception:
                continue
        if not times:
            return 70.0
        avg = sum(times) / len(times)
        score = max(0.0, min(100.0, 100 - avg / 50))
        return round(score, 1)

    def _calc_error_score(self, agent_name: str) -> float:
        learnings_dir = self.facts_base / "learnings"
        errors = 0
        if learnings_dir.exists():
            error_file = learnings_dir / "ERRORS.md"
            if error_file.exists():
                text = error_file.read_text()
                today = date.today()
                for line in text.split("\n"):
                    if "[error]" in line.lower() or "❌" in line:
                        try:
                            parts = line.split("[")
                            if len(parts) > 1:
                                date_str = parts[1][:10]
                                d = datetime.strptime(date_str, "%Y-%m-%d").date()
                                if (today - d).days <= 1:
                                    errors += 1
                        except Exception:
                            errors += 1
        if errors == 0:
            return 100.0
        if errors <= 1:
            return 80.0
        if errors <= 3:
            return 60.0
        return max(20.0, 100.0 - errors * 15)

    def _calc_learning_score(self, agent_name: str) -> float:
        quests = self._read_daily_quests()
        if not quests:
            return 65.0
        completed = sum(1 for q in quests if q.get("completed"))
        ratio = completed / len(quests)
        return round(40 + ratio * 60, 1)

    def _calc_activity_score(self, agent_name: str) -> float:
        today = date.today()
        count = 0
        summary_dir = self.facts_base / "summary"
        if summary_dir.exists():
            for f in summary_dir.glob("*summary*.md"):
                try:
                    mtime = datetime.fromtimestamp(f.stat().st_mtime).date()
                    if mtime >= today - timedelta(days=1):
                        text = f.read_text()
                        count += text.count("\n") + len(text) // 200
                except Exception:
                    continue
        ratio = min(count / self.MIN_ACCEPTABLE_OPERATIONS, 1.0)
        return round(20 + ratio * 80, 1)

    def _read_daily_quests(self) -> list[dict]:
        data_dir = self.facts_base / "data"
        quests: list[dict] = []
        if data_dir.exists():
            qf = data_dir / "daily_quests.json"
            if qf.exists():
                try:
                    quests = json.loads(qf.read_text())
                except Exception:
                    pass
        return quests

    def _score_to_grade(self, score: float) -> str:
        if score >= 90:
            return "A 优秀"
        if score >= 80:
            return "B 良好"
        if score >= 70:
            return "C 一般"
        if score >= 60:
            return "D 较差"
        return "F 危险"

    def _generate_advice(
        self, metrics: dict[str, float]
    ) -> tuple[list[str], list[str]]:
        issues: list[str] = []
        suggestions: list[str] = []

        if metrics["记忆完整性"] < 70:
            issues.append("记忆文件数量偏少")
            suggestions.append("增加日常记忆记录频率")
        if metrics["响应速度"] < 70:
            issues.append("响应速度偏慢")
            suggestions.append("优化上下文压缩策略")
        if metrics["错误率"] < 70:
            issues.append("错误率偏高")
            suggestions.append("查看 ERRORS.md 分析错误原因")
        if metrics["学习进度"] < 70:
            issues.append("任务完成率偏低")
            suggestions.append("完成每日任务提升学习进度")
        if metrics["活跃度"] < 70:
            issues.append("活跃度偏低")
            suggestions.append("保持每日登录和操作习惯")

        if not issues:
            issues.append("无明显问题")
        if not suggestions:
            suggestions.append("继续保持当前状态")

        return issues, suggestions

    def generate_dashboard(self, agent_name: str) -> str:
        """生成可视化仪表盘（文本版）"""
        score = self.calculate_health_score(agent_name)
        bar = self._progress_bar(score.total_score)
        lines = [
            "╔══════════════════════════════════════════════════╗",
            f"║  🏥 Anima 健康仪表盘 — {agent_name:<20} ║",
            "╠══════════════════════════════════════════════════╣",
            f"║  综合评分：{score.total_score:.0f}/100  📊 等级：{score.grade:<15} ║",
            f"║  {bar}  ║",
            "╠══════════════════════════════════════════════════╣",
        ]
        icons = ["├─", "├─", "├─", "├─", "└─"]
        labels = list(score.metrics.keys())
        for i, (label, val) in enumerate(score.metrics.items()):
            pbar = self._progress_bar(val)
            lines.append(f"║  {icons[i]} {label}  {pbar}  {val:.0f}/100   ║")
        lines.append("╠══════════════════════════════════════════════════╣")
        if score.issues:
            lines.append("║  ⚠️ 发现问题：                                   ║")
            for issue in score.issues[:3]:
                lines.append(f"║  • {issue:<40}  ║")
        if score.suggestions:
            lines.append("║  💡 建议：                                       ║")
            for sug in score.suggestions[:3]:
                lines.append(f"║  • {sug:<40}  ║")
        lines.append("╚══════════════════════════════════════════════════╝")
        return "\n".join(lines)

    def _progress_bar(self, value: float, width: int = 20) -> str:
        filled = int(round(value / 100 * width))
        block = "█" * filled + "░" * (width - filled)
        return f"[{block}]"

    def check_health(self, agent_name: str) -> bool:
        """快速检查是否健康（分数 >= 60）"""
        return self.calculate_health_score(agent_name).total_score >= 60
