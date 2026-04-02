#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Anima-AIOS v6.4.0 - Promotion Engine

Promotion Decision Tree 模块
明确学习条目该 promote 到哪个文件，减少决策犹豫。
"""

from __future__ import annotations

import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional


# ─── 行为/风格关键词 ─────────────────────────────────────────────────────────
BEHAVIOR_KEYWORDS = [
    "沟通风格", "错误响应", "行为准则", "措辞", "交流方式",
    "偏好", "个人偏好",
    "communication", "style", "tone", "preference", "habit",
    "response", "manner", "attitude", "personality",
    "友好", "亲和", "表情", "问候",
]

# ─── 工作流/自动化关键词 ─────────────────────────────────────────────────────
WORKFLOW_KEYWORDS = [
    "流程", "自动化", "提交流程", "发布流程", "CR", "Code Review",
    "工作流", "pipeline", "CI/CD", "构建", "部署", "发布",
    "workflow", "automation", "submit", "release", "deploy",
    "process", "pipeline", "continuous", "integration",
    "提交",
]

# ─── 工具/技术关键词 ─────────────────────────────────────────────────────────
TOOL_KEYWORDS = [
    "工具", "API", "限制", "配置", "使用技巧", "快捷键",
    "IDE", "编辑器", "命令", "工具技巧", "参数", "选项",
    "tool", "api", "limit", "config", "setting", "usage",
    "shortcut", "command", "flag", "option", "plugin",
]


# ─── 数据结构 ───────────────────────────────────────────────────────────────


@dataclass
class PromotionDecision:
    """Promotion 决策结果"""
    target_file: str          # SOUL.md / AGENTS.md / TOOLS.md / None
    reason: str               # 决策原因
    confidence: float         # 0.0-1.0
    suggested_content: str    # 建议写入的内容

    def __post_init__(self):
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("confidence must be between 0.0 and 1.0")


@dataclass
class PromotionResult:
    """Promotion 执行结果"""
    success: bool
    file_updated: Optional[str] = None
    content_added: Optional[str] = None
    message: str = ""


# ─── PromotionEngine ─────────────────────────────────────────────────────────


class PromotionEngine:
    """Promotion 决策引擎"""

    # 目标文件常量
    TARGET_SOUL = "SOUL.md"
    TARGET_AGENTS = "AGENTS.md"
    TARGET_TOOLS = "TOOLS.md"
    TARGET_NONE = None

    def __init__(self, workspace_dir: Path) -> None:
        self.workspace_dir = Path(workspace_dir)
        self.learnings_dir = self.workspace_dir / ".learnings"

    # ── 公开 API ─────────────────────────────────────────────────────────────

    def decide_target(self, entry) -> PromotionDecision:
        """
        决定学习条目该 promote 到哪里。

        Decision Tree:
        1. 行为/风格相关 → SOUL.md
        2. 工作流/自动化相关 → AGENTS.md
        3. 工具/技术相关 → TOOLS.md
        4. 其他 → None (留在 .learnings, 标记为 project_specific)
        """
        summary = entry.summary if hasattr(entry, "summary") else str(entry)
        details = entry.details if hasattr(entry, "details") else ""
        content = f"{summary} {details}".lower()

        # Step 1: 检查行为/风格
        if self._matches_keywords(content, BEHAVIOR_KEYWORDS):
            return self._build_decision(
                target=self.TARGET_SOUL,
                reason="内容涉及行为/风格",
                confidence=self._calc_confidence(content, BEHAVIOR_KEYWORDS),
                entry=entry,
            )

        # Step 2: 检查工作流/自动化
        if self._matches_keywords(content, WORKFLOW_KEYWORDS):
            return self._build_decision(
                target=self.TARGET_AGENTS,
                reason="内容涉及工作流/自动化",
                confidence=self._calc_confidence(content, WORKFLOW_KEYWORDS),
                entry=entry,
            )

        # Step 3: 检查工具/技术
        if self._matches_keywords(content, TOOL_KEYWORDS):
            return self._build_decision(
                target=self.TARGET_TOOLS,
                reason="内容涉及工具/技术",
                confidence=self._calc_confidence(content, TOOL_KEYWORDS),
                entry=entry,
            )

        # Step 4: 无法分类，留在 .learnings
        return PromotionDecision(
            target_file=None,
            reason="无法分类，保留在 .learnings/，标记为 project_specific",
            confidence=0.5,
            suggested_content=self._format_entry_content(entry),
        )

    def promote(
        self,
        entry,
        decision: PromotionDecision,
        dry_run: bool = False,
    ) -> PromotionResult:
        """
        执行 Promote。

        Args:
            entry: LearningEntry 对象
            decision: PromotionDecision 决策结果
            dry_run: True 则只返回建议，不实际写入

        Returns:
            PromotionResult: 执行结果
        """
        if decision.target_file is None:
            return PromotionResult(
                success=True,
                file_updated=None,
                content_added=None,
                message="无需 promote，内容保留在 .learnings/",
            )

        content = self._build_promotion_block(entry, decision)

        if dry_run:
            return PromotionResult(
                success=True,
                file_updated=decision.target_file,
                content_added=content,
                message=f"[DRY RUN] 建议写入 {decision.target_file}",
            )

        # 实际写入
        target_path = self.workspace_dir / decision.target_file
        try:
            self._append_to_file(target_path, content)
            return PromotionResult(
                success=True,
                file_updated=decision.target_file,
                content_added=content,
                message=f"成功写入 {decision.target_file}",
            )
        except Exception as e:
            return PromotionResult(
                success=False,
                file_updated=None,
                content_added=None,
                message=f"写入失败: {e}",
            )

    def rollback(self, entry_id: str, target_file: str) -> PromotionResult:
        """
        回滚 Promote：从目标文件移除该条目。

        通过 entry_id 定位并移除对应块。
        """
        if target_file not in (self.TARGET_SOUL, self.TARGET_AGENTS, self.TARGET_TOOLS):
            return PromotionResult(
                success=False,
                message=f"不支持回滚文件: {target_file}",
            )

        target_path = self.workspace_dir / target_file
        if not target_path.exists():
            return PromotionResult(
                success=False,
                message=f"文件不存在: {target_path}",
            )

        # 读取文件内容，移除对应块
        try:
            lines = target_path.read_text(encoding="utf-8").splitlines()
            new_lines = []
            skip_block = False
            entry_marker = f"**来源**：{entry_id}"

            for line in lines:
                if entry_marker in line:
                    skip_block = True
                    continue
                if skip_block:
                    # 检测块结束（下一个 ## 开头或文件末尾）
                    if line.startswith("## ") or line.strip() == "":
                        # 再次检查是否是块的开始
                        if not line.startswith(f"## {entry_id}"):
                            skip_block = False
                            new_lines.append(line)
                    continue
                new_lines.append(line)

            # 过滤连续空行
            result_lines = []
            prev_empty = False
            for line in new_lines:
                is_empty = line.strip() == ""
                if is_empty and prev_empty:
                    continue
                result_lines.append(line)
                prev_empty = is_empty

            target_path.write_text("\n".join(result_lines) + "\n", encoding="utf-8")

            return PromotionResult(
                success=True,
                file_updated=target_file,
                message=f"成功回滚，移除了 {entry_id}",
            )
        except Exception as e:
            return PromotionResult(
                success=False,
                message=f"回滚失败: {e}",
            )

    # ── 私有方法 ─────────────────────────────────────────────────────────────

    def _matches_keywords(self, content: str, keywords: list[str]) -> bool:
        """检查内容是否匹配关键词列表"""
        for kw in keywords:
            if kw.lower() in content:
                return True
        return False

    def _calc_confidence(self, content: str, keywords: list[str]) -> float:
        """计算匹配置信度（基于关键词出现次数）"""
        count = sum(1 for kw in keywords if kw.lower() in content)
        # 1个关键词=0.6，每增加1个+0.1，上限0.95
        confidence = min(0.6 + (count - 1) * 0.1, 0.95)
        return round(confidence, 2)

    def _build_decision(self, target: str, reason: str, confidence: float, entry) -> PromotionDecision:
        """构建决策结果"""
        return PromotionDecision(
            target_file=target,
            reason=reason,
            confidence=confidence,
            suggested_content=self._build_promotion_block(entry, target),
        )

    def _build_promotion_block(self, entry, decision: PromotionDecision) -> str:
        """构建要写入的 promotion 块"""
        entry_id = entry.id if hasattr(entry, "id") else "unknown"
        summary = entry.summary if hasattr(entry, "summary") else str(entry)
        details = entry.details if hasattr(entry, "details") else ""
        suggested_action = entry.suggested_action if hasattr(entry, "suggested_action") else ""

        block = f"""## {summary}

**来源**：{entry_id}  
**Promoted**：{datetime.now().strftime("%Y-%m-%d")}

### 核心要点
{summary}

### 具体指导
{suggested_action}

### 案例
{details}
"""
        return block

    def _format_entry_content(self, entry) -> str:
        """格式化条目内容（用于 None 决策）"""
        summary = entry.summary if hasattr(entry, "summary") else str(entry)
        return f"- [{entry.id if hasattr(entry, 'id') else 'unknown'}] {summary} _(project_specific)_"

    def _append_to_file(self, path: Path, content: str) -> None:
        """追加内容到文件（自动创建目录和文件）"""
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            existing = path.read_text(encoding="utf-8")
            # 避免重复添加
            if content.strip() in existing:
                return
            path.write_text(existing.rstrip() + "\n" + content, encoding="utf-8")
        else:
            path.write_text(content, encoding="utf-8")
