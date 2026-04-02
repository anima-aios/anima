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
Anima-AIOS v6.4.0 - Pattern Tracker Tests

测试 Recurring Pattern 追踪器的核心功能
"""

import sys
import unittest
import tempfile
import json
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, field
from typing import Optional, List

# 添加核心模块路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'core'))

from pattern_tracker import PatternTracker, RecurringPattern, LearningEntry


class TestPatternTrackerBasic(unittest.TestCase):
    """PatternTracker 基础功能测试"""
    
    def setUp(self):
        """测试前准备"""
        self.temp_dir = tempfile.mkdtemp()
        self.learnings_dir = Path(self.temp_dir) / "learnings"
        self.learnings_dir.mkdir(parents=True, exist_ok=True)
        self.tracker = PatternTracker(self.learnings_dir)
    
    def tearDown(self):
        """测试后清理"""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_initialization(self):
        """测试初始化"""
        self.assertEqual(self.tracker.learnings_dir, self.learnings_dir)
        self.assertIsInstance(self.tracker.patterns_dir, Path)
        self.assertTrue(self.tracker.patterns_dir.exists())
    
    def test_track_learning_new_pattern(self):
        """测试追踪新的学习条目"""
        entry = LearningEntry(
            pattern_key="test_pattern_1",
            content="这是一个测试学习内容",
            category="testing",
            source="test"
        )
        
        result = self.tracker.track_learning(entry)
        
        # 首次追踪应该返回创建的pattern
        self.assertIsNotNone(result)
        self.assertIsInstance(result, RecurringPattern)
        self.assertEqual(result.pattern_key, "test_pattern_1")
        self.assertEqual(result.recurrence_count, 1)
    
    def test_track_learning_increments_count(self):
        """测试追踪同一pattern_key时递增计数"""
        entry1 = LearningEntry(
            pattern_key="repeatable_pattern",
            content="第一次学习",
            category="testing",
            source="test"
        )
        
        entry2 = LearningEntry(
            pattern_key="repeatable_pattern",
            content="第二次学习",
            category="testing",
            source="test"
        )
        
        self.tracker.track_learning(entry1)
        pattern = self.tracker.track_learning(entry2)
        
        # 应该递增recurrence_count
        self.assertEqual(pattern.recurrence_count, 2)
    
    def test_track_learning_third_time_triggers_promotion_check(self):
        """测试第三次追踪触发promotion评估"""
        for i in range(3):
            entry = LearningEntry(
                pattern_key="promotion_test",
                content=f"第{i+1}次学习",
                category="testing",
                source="test"
            )
            self.tracker.track_learning(entry)
        
        pattern = self.tracker.get_pattern("promotion_test")
        
        # 第三次应该触发promotion check
        self.assertGreaterEqual(pattern.recurrence_count, 3)
    
    def test_get_pattern_exists(self):
        """测试获取存在的pattern"""
        entry = LearningEntry(
            pattern_key="get_test",
            content="测试获取",
            category="testing",
            source="test"
        )
        
        self.tracker.track_learning(entry)
        pattern = self.tracker.get_pattern("get_test")
        
        self.assertIsNotNone(pattern)
        self.assertEqual(pattern.pattern_key, "get_test")
    
    def test_get_pattern_not_exists(self):
        """测试获取不存在的pattern"""
        result = self.tracker.get_pattern("nonexistent_pattern")
        
        self.assertIsNone(result)
    
    def test_get_all_patterns(self):
        """测试获取所有patterns"""
        # 创建多个patterns
        for i in range(3):
            entry = LearningEntry(
                pattern_key=f"pattern_{i}",
                content=f"内容{i}",
                category="testing",
                source="test"
            )
            self.tracker.track_learning(entry)
        
        patterns = self.tracker.get_all_patterns()
        
        self.assertEqual(len(patterns), 3)
    
    def test_get_all_patterns_filter_by_status(self):
        """测试按状态过滤patterns"""
        # 创建active pattern
        entry1 = LearningEntry(
            pattern_key="active_pattern",
            content="活动pattern",
            category="testing",
            source="test"
        )
        self.tracker.track_learning(entry1)
        
        # 创建并解决的pattern
        entry2 = LearningEntry(
            pattern_key="resolved_pattern",
            content="已解决pattern",
            category="testing",
            source="test"
        )
        self.tracker.track_learning(entry2)
        self.tracker.resolve_pattern("resolved_pattern", "已解决")
        
        # 按status过滤
        active_patterns = self.tracker.get_all_patterns(status="active")
        resolved_patterns = self.tracker.get_all_patterns(status="resolved")
        
        self.assertEqual(len(active_patterns), 1)
        self.assertEqual(active_patterns[0].pattern_key, "active_pattern")
        self.assertEqual(len(resolved_patterns), 1)
        self.assertEqual(resolved_patterns[0].pattern_key, "resolved_pattern")
    
    def test_get_all_patterns_filter_by_category(self):
        """测试按category过滤patterns"""
        entry1 = LearningEntry(
            pattern_key="cat_test_1",
            content="内容1",
            category="category_a",
            source="test"
        )
        entry2 = LearningEntry(
            pattern_key="cat_test_2",
            content="内容2",
            category="category_b",
            source="test"
        )
        
        self.tracker.track_learning(entry1)
        self.tracker.track_learning(entry2)
        
        patterns_a = self.tracker.get_all_patterns(category="category_a")
        patterns_b = self.tracker.get_all_patterns(category="category_b")
        
        self.assertEqual(len(patterns_a), 1)
        self.assertEqual(patterns_a[0].category, "category_a")
        self.assertEqual(len(patterns_b), 1)
        self.assertEqual(patterns_b[0].category, "category_b")


class TestPatternTrackerResolve(unittest.TestCase):
    """PatternTracker 解决功能测试"""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.learnings_dir = Path(self.temp_dir) / "learnings"
        self.learnings_dir.mkdir(parents=True, exist_ok=True)
        self.tracker = PatternTracker(self.learnings_dir)
    
    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_resolve_pattern(self):
        """测试解决pattern"""
        entry = LearningEntry(
            pattern_key="to_resolve",
            content="将要被解决",
            category="testing",
            source="test"
        )
        self.tracker.track_learning(entry)
        
        # 解决pattern
        self.tracker.resolve_pattern("to_resolve", "已找到解决方案")
        
        pattern = self.tracker.get_pattern("to_resolve")
        
        self.assertEqual(pattern.status, "resolved")
        self.assertEqual(pattern.resolution, "已找到解决方案")
    
    def test_resolve_nonexistent_pattern_raises(self):
        """测试解决不存在的pattern"""
        with self.assertRaises(ValueError):
            self.tracker.resolve_pattern("nonexistent", "solution")


class TestPatternTrackerPromotion(unittest.TestCase):
    """PatternTracker Promotion判断测试"""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.learnings_dir = Path(self.temp_dir) / "learnings"
        self.learnings_dir.mkdir(parents=True, exist_ok=True)
        self.tracker = PatternTracker(self.learnings_dir)
    
    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_should_promote_below_threshold(self):
        """测试低于阈值时不promote"""
        # 只追踪2次
        for i in range(2):
            entry = LearningEntry(
                pattern_key="not_yet",
                content=f"第{i+1}次",
                category="testing",
                source="test"
            )
            self.tracker.track_learning(entry)
        
        should = self.tracker.should_promote("not_yet")
        
        self.assertFalse(should)
    
    def test_should_promote_at_threshold(self):
        """测试达到阈值时promote"""
        # 追踪3次（阈值）
        for i in range(3):
            entry = LearningEntry(
                pattern_key="threshold_test",
                content=f"第{i+1}次",
                category="testing",
                source="test"
            )
            self.tracker.track_learning(entry)
        
        should = self.tracker.should_promote("threshold_test")
        
        self.assertTrue(should)
    
    def test_should_promote_above_threshold(self):
        """测试超过阈值时promote"""
        # 追踪5次
        for i in range(5):
            entry = LearningEntry(
                pattern_key="above_threshold",
                content=f"第{i+1}次",
                category="testing",
                source="test"
            )
            self.tracker.track_learning(entry)
        
        should = self.tracker.should_promote("above_threshold")
        
        self.assertTrue(should)
    
    def test_should_promote_nonexistent(self):
        """测试不存在的pattern"""
        should = self.tracker.should_promote("nonexistent")
        
        self.assertFalse(should)


class TestRecurringPatternStructure(unittest.TestCase):
    """RecurringPattern 数据结构测试"""
    
    def test_pattern_creation(self):
        """测试Pattern创建"""
        pattern = RecurringPattern(
            pattern_key="test_key",
            category="test_category",
            content="Test content summary",
            recurrence_count=1,
            status="active",
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        self.assertEqual(pattern.pattern_key, "test_key")
        self.assertEqual(pattern.category, "test_category")
        self.assertEqual(pattern.recurrence_count, 1)
        self.assertEqual(pattern.status, "active")
    
    def test_pattern_with_resolution(self):
        """测试带resolution的Pattern"""
        pattern = RecurringPattern(
            pattern_key="resolved_key",
            category="test",
            content="Content",
            recurrence_count=5,
            status="resolved",
            resolution="Fixed by doing X",
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        self.assertEqual(pattern.status, "resolved")
        self.assertEqual(pattern.resolution, "Fixed by doing X")


class TestLearningEntryStructure(unittest.TestCase):
    """LearningEntry 数据结构测试"""
    
    def test_entry_creation(self):
        """测试Entry创建"""
        entry = LearningEntry(
            pattern_key="entry_key",
            content="Entry content",
            category="test",
            source="test_source"
        )
        
        self.assertEqual(entry.pattern_key, "entry_key")
        self.assertEqual(entry.content, "Entry content")
        self.assertEqual(entry.category, "test")
        self.assertEqual(entry.source, "test_source")
    
    def test_entry_with_optional_fields(self):
        """测试带可选字段的Entry"""
        entry = LearningEntry(
            pattern_key="full_entry",
            content="Full content",
            category="test",
            source="source",
            metadata={"key": "value"}
        )
        
        self.assertEqual(entry.metadata["key"], "value")


class TestPatternTrackerPersistence(unittest.TestCase):
    """PatternTracker 持久化测试"""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.learnings_dir = Path(self.temp_dir) / "learnings"
        self.learnings_dir.mkdir(parents=True, exist_ok=True)
        self.tracker = PatternTracker(self.learnings_dir)
    
    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_pattern_persists_after_reload(self):
        """测试pattern在重新加载后持久化"""
        entry = LearningEntry(
            pattern_key="persist_test",
            content="持久化测试",
            category="testing",
            source="test"
        )
        self.tracker.track_learning(entry)
        
        # 创建新的tracker实例
        tracker2 = PatternTracker(self.learnings_dir)
        
        # 验证pattern存在
        pattern = tracker2.get_pattern("persist_test")
        self.assertIsNotNone(pattern)
        self.assertEqual(pattern.recurrence_count, 1)


def run_tests():
    """运行所有测试"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestPatternTrackerBasic))
    suite.addTests(loader.loadTestsFromTestCase(TestPatternTrackerResolve))
    suite.addTests(loader.loadTestsFromTestCase(TestPatternTrackerPromotion))
    suite.addTests(loader.loadTestsFromTestCase(TestRecurringPatternStructure))
    suite.addTests(loader.loadTestsFromTestCase(TestLearningEntryStructure))
    suite.addTests(loader.loadTestsFromTestCase(TestPatternTrackerPersistence))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
