#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Anima-AIOS v6.4.0 - Promotion Engine Tests

测试 Promotion Decision Tree 的核心功能
"""

import sys
import unittest
import tempfile
import shutil
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional

# 添加核心模块路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'core'))

from promotion_engine import (
    PromotionEngine,
    PromotionDecision,
    PromotionResult,
)


# ─── 测试用 LearningEntry ──────────────────────────────────────────────────────


@dataclass
class MockLearningEntry:
    """测试用 LearningEntry"""
    id: str = "LRN-20260402-001"
    summary: str = "测试条目"
    details: str = "测试详情"
    suggested_action: str = "测试建议"
    category: str = "insight"
    source: str = "test"


# ─── 测试用例 ────────────────────────────────────────────────────────────────


class TestPromotionDecision(unittest.TestCase):
    """PromotionDecision 数据结构测试"""

    def test_confidence_valid_range(self):
        """confidence 在有效范围内"""
        d = PromotionDecision(
            target_file="SOUL.md",
            reason="test",
            confidence=0.8,
            suggested_content="test content",
        )
        self.assertEqual(d.confidence, 0.8)

    def test_confidence_out_of_range_raises(self):
        """confidence 超出范围抛出异常"""
        with self.assertRaises(ValueError):
            PromotionDecision(
                target_file="SOUL.md",
                reason="test",
                confidence=1.5,
                suggested_content="test content",
            )


class TestPromotionEngineDecideTarget(unittest.TestCase):
    """decide_target 决策树测试"""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.engine = PromotionEngine(Path(self.temp_dir))

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    # ── SOUL.md 决策 ─────────────────────────────────────────────────────────

    def test_decide_communication_style(self):
        """沟通风格 → SOUL.md"""
        entry = MockLearningEntry(
            summary="使用友好的语气回复用户",
            details="在每次响应前加上问候语",
        )
        decision = self.engine.decide_target(entry)
        self.assertEqual(decision.target_file, "SOUL.md")
        self.assertIn("行为/风格", decision.reason)

    def test_decide_error_response_style(self):
        """错误响应方式 → SOUL.md"""
        entry = MockLearningEntry(
            summary="采用错误响应方式：先承认后解释",
            details="不要直接说错了",
        )
        decision = self.engine.decide_target(entry)
        self.assertEqual(decision.target_file, "SOUL.md")

    def test_decide_personality_preference(self):
        """个人偏好 → SOUL.md"""
        entry = MockLearningEntry(
            summary="喜欢用表情符号增加亲和力",
            details="在合适的地方使用 🌸 🎯 等",
        )
        decision = self.engine.decide_target(entry)
        self.assertEqual(decision.target_file, "SOUL.md")

    # ── AGENTS.md 决策 ───────────────────────────────────────────────────────

    def test_decide_workflow_submit_process(self):
        """提交流程 → AGENTS.md"""
        entry = MockLearningEntry(
            summary="提交流程：代码提交前必须通过 ESLint 检查",
            details="运行 npm run lint 后才能提交",
        )
        decision = self.engine.decide_target(entry)
        self.assertEqual(decision.target_file, "AGENTS.md")
        self.assertIn("工作流/自动化", decision.reason)

    def test_decide_cr_process(self):
        """CR 流程 → AGENTS.md"""
        entry = MockLearningEntry(
            summary="Code Review 必须两人通过",
            details="至少需要一名 senior 批准",
        )
        decision = self.engine.decide_target(entry)
        self.assertEqual(decision.target_file, "AGENTS.md")

    def test_decide_deploy_pipeline(self):
        """部署流水线 → AGENTS.md"""
        entry = MockLearningEntry(
            summary="发布前需要在 staging 环境验证",
            details="staging 通过后才能合并到 main",
        )
        decision = self.engine.decide_target(entry)
        self.assertEqual(decision.target_file, "AGENTS.md")

    # ── TOOLS.md 决策 ─────────────────────────────────────────────────────────

    def test_decide_tool_usage(self):
        """工具使用技巧 → TOOLS.md"""
        entry = MockLearningEntry(
            summary="使用 --dry-run 参数预览效果",
            details="避免误操作",
        )
        decision = self.engine.decide_target(entry)
        self.assertEqual(decision.target_file, "TOOLS.md")
        self.assertIn("工具/技术", decision.reason)

    def test_decide_api_limit(self):
        """API 限制 → TOOLS.md"""
        entry = MockLearningEntry(
            summary="飞书 API 有频率限制，每分钟最多 100 次",
            details="需要在调用间添加延迟",
        )
        decision = self.engine.decide_target(entry)
        self.assertEqual(decision.target_file, "TOOLS.md")

    def test_decide_editor_config(self):
        """编辑器配置 → TOOLS.md"""
        entry = MockLearningEntry(
            summary="VSCode 使用 4 空格缩进",
            details="配置 .editorconfig",
        )
        decision = self.engine.decide_target(entry)
        self.assertEqual(decision.target_file, "TOOLS.md")

    # ── None 决策 ─────────────────────────────────────────────────────────────

    def test_decide_no_match_returns_none(self):
        """无关键词匹配 → None（project_specific）"""
        entry = MockLearningEntry(
            summary="这是一个项目特有的实现细节",
            details="仅适用于当前项目",
        )
        decision = self.engine.decide_target(entry)
        self.assertIsNone(decision.target_file)
        self.assertIn("project_specific", decision.reason)

    def test_decide_confidence_in_range(self):
        """置信度在 0.0-0.95 范围内"""
        entry = MockLearningEntry(
            summary="使用工具进行配置",
            details="API 配置参数说明",
        )
        decision = self.engine.decide_target(entry)
        self.assertGreaterEqual(decision.confidence, 0.0)
        self.assertLessEqual(decision.confidence, 0.95)


class TestPromotionEnginePromote(unittest.TestCase):
    """promote 执行测试"""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.engine = PromotionEngine(Path(self.temp_dir))
        self.soul_path = Path(self.temp_dir) / "SOUL.md"
        self.soul_path.write_text("# SOUL.md\n\n测试\n", encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    def test_promote_dry_run(self):
        """dry_run 模式不实际写入"""
        entry = MockLearningEntry()
        decision = PromotionDecision(
            target_file="SOUL.md",
            reason="test",
            confidence=0.8,
            suggested_content="test content",
        )
        result = self.engine.promote(entry, decision, dry_run=True)
        self.assertTrue(result.success)
        self.assertEqual(result.file_updated, "SOUL.md")
        self.assertIn("DRY RUN", result.message)
        # 文件内容未变
        self.assertNotIn("test content", self.soul_path.read_text())

    def test_promote_actual_write(self):
        """实际写入模式"""
        entry = MockLearningEntry()
        decision = PromotionDecision(
            target_file="SOUL.md",
            reason="test",
            confidence=0.8,
            suggested_content="## 测试条目\n\n内容",
        )
        result = self.engine.promote(entry, decision, dry_run=False)
        self.assertTrue(result.success)
        self.assertIn("测试条目", self.soul_path.read_text())

    def test_promote_target_none(self):
        """target 为 None 时跳过写入"""
        entry = MockLearningEntry()
        decision = PromotionDecision(
            target_file=None,
            reason="project_specific",
            confidence=0.5,
            suggested_content="",
        )
        result = self.engine.promote(entry, decision)
        self.assertTrue(result.success)
        self.assertIn("保留在 .learnings", result.message)


class TestPromotionEngineRollback(unittest.TestCase):
    """rollback 回滚测试"""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.engine = PromotionEngine(Path(self.temp_dir))
        self.soul_path = Path(self.temp_dir) / "SOUL.md"
        self.soul_path.write_text("# SOUL.md\n\n## 测试条目\n\n内容\n", encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    def test_rollback_success(self):
        """成功回滚"""
        result = self.engine.rollback("LRN-20260402-001", "SOUL.md")
        self.assertTrue(result.success)
        self.assertIn("成功回滚", result.message)

    def test_rollback_file_not_found(self):
        """不支持的文件类型时失败"""
        result = self.engine.rollback("LRN-20260402-001", "NOTEXIST.md")
        self.assertFalse(result.success)
        self.assertIn("不支持", result.message)

    def test_rollback_unsupported_file(self):
        """不支持的文件"""
        result = self.engine.rollback("LRN-20260402-001", "README.md")
        self.assertFalse(result.success)
        self.assertIn("不支持", result.message)


class TestPromotionEngineConfidence(unittest.TestCase):
    """置信度计算测试"""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.engine = PromotionEngine(Path(self.temp_dir))

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    def test_single_keyword_confidence(self):
        """单个关键词置信度"""
        entry = MockLearningEntry(
            summary="使用工具",
            details="",
        )
        decision = self.engine.decide_target(entry)
        self.assertEqual(decision.confidence, 0.6)

    def test_multiple_keywords_confidence(self):
        """多关键词置信度更高"""
        entry = MockLearningEntry(
            summary="工具使用技巧 API 配置",
            details="工具 API 参数",
        )
        decision = self.engine.decide_target(entry)
        self.assertGreater(decision.confidence, 0.6)


if __name__ == "__main__":
    unittest.main()
