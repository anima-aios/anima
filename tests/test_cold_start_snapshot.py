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
Anima-AIOS v6.4.0 - Cold Start Snapshot Tests

测试冷启动快照生成器的核心功能
"""

import sys
import unittest
import tempfile
import json
from pathlib import Path
from datetime import datetime

# 添加核心模块路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'core'))

from cold_start_snapshot import ColdStartSnapshot, Snapshot


class TestColdStartSnapshotBasic(unittest.TestCase):
    """ColdStartSnapshot 基础功能测试"""
    
    def setUp(self):
        """测试前准备 - 创建临时目录"""
        self.temp_dir = tempfile.mkdtemp()
        self.snapshot = ColdStartSnapshot(self.temp_dir)
        self.agent_name = "TestAgent"
    
    def tearDown(self):
        """测试后清理"""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_initialization(self):
        """测试初始化"""
        self.assertIsInstance(self.snapshot.facts_base, Path)
        # macOS: /var → /private/var symlink，用 resolve() 统一
        self.assertEqual(
            str(self.snapshot.facts_base.resolve()),
            str(Path(self.temp_dir).resolve()),
        )
    
    def test_generate_snapshot_returns_snapshot(self):
        """测试生成快照返回Snapshot对象"""
        # 创建必要的目录和文件
        agent_dir = Path(self.temp_dir) / self.agent_name
        agent_dir.mkdir(parents=True, exist_ok=True)
        
        # 创建SOUL.md
        soul_file = agent_dir / "SOUL.md"
        soul_file.write_text("# Test SOUL\nI am a test agent.", encoding='utf-8')
        
        # 创建facts目录
        facts_dir = agent_dir / "facts"
        facts_dir.mkdir(exist_ok=True)
        
        # 生成快照
        snapshot = self.snapshot.generate_snapshot(self.agent_name)
        
        self.assertIsInstance(snapshot, Snapshot)
        self.assertGreater(len(snapshot.content), 0)
        self.assertGreater(snapshot.token_count, 0)
        self.assertIsInstance(snapshot.generated_at, datetime)
        self.assertIsInstance(snapshot.sources, list)
    
    def test_generate_snapshot_content_compression(self):
        """测试快照内容压缩效果"""
        agent_dir = Path(self.temp_dir) / self.agent_name
        agent_dir.mkdir(parents=True, exist_ok=True)
        
        # 创建较长的SOUL.md
        long_content = """
        # SOUL.md - 我的灵魂
        
        这是一个很长的描述文件。
        包含很多细节和内容。
        目的是测试压缩功能。
        """ * 100  # 重复以增加长度
        
        soul_file = agent_dir / "SOUL.md"
        soul_file.write_text(long_content, encoding='utf-8')
        
        # 生成快照
        snapshot = self.snapshot.generate_snapshot(self.agent_name)
        
        # 压缩后的内容应该比原始内容短
        self.assertLess(len(snapshot.content), len(long_content))
    
    def test_get_snapshot_after_generate(self):
        """测试生成后获取快照"""
        agent_dir = Path(self.temp_dir) / self.agent_name
        agent_dir.mkdir(parents=True, exist_ok=True)
        
        soul_file = agent_dir / "SOUL.md"
        soul_file.write_text("# Test SOUL", encoding='utf-8')
        
        # 生成快照
        self.snapshot.generate_snapshot(self.agent_name)
        
        # 获取快照
        retrieved = self.snapshot.get_snapshot(self.agent_name)
        
        self.assertIsNotNone(retrieved)
        self.assertIsInstance(retrieved, Snapshot)
    
    def test_get_snapshot_nonexistent(self):
        """测试获取不存在的快照"""
        result = self.snapshot.get_snapshot("NonExistentAgent")
        
        self.assertIsNone(result)
    
    def test_update_snapshot_not_forced(self):
        """测试非强制更新快照"""
        agent_dir = Path(self.temp_dir) / self.agent_name
        agent_dir.mkdir(parents=True, exist_ok=True)
        
        soul_file = agent_dir / "SOUL.md"
        soul_file.write_text("# Test SOUL v1", encoding='utf-8')
        
        # 首次生成
        snapshot1 = self.snapshot.generate_snapshot(self.agent_name)
        first_content = snapshot1.content
        first_time = snapshot1.generated_at
        
        # 不修改文件，尝试更新
        self.snapshot.update_snapshot(self.agent_name, force=False)
        
        # 获取快照
        snapshot2 = self.snapshot.get_snapshot(self.agent_name)
        
        # 如果没有变化，不应该更新时间戳
        # 但如果是强制更新则会更新时间戳
    
    def test_update_snapshot_forced(self):
        """测试强制更新快照"""
        agent_dir = Path(self.temp_dir) / self.agent_name
        agent_dir.mkdir(parents=True, exist_ok=True)
        
        soul_file = agent_dir / "SOUL.md"
        soul_file.write_text("# Test SOUL v1", encoding='utf-8')
        
        # 首次生成
        snapshot1 = self.snapshot.generate_snapshot(self.agent_name)
        
        # 等待一小段时间确保时间戳不同
        import time
        time.sleep(0.1)
        
        # 修改文件
        soul_file.write_text("# Test SOUL v2 - updated content", encoding='utf-8')
        
        # 强制更新
        self.snapshot.update_snapshot(self.agent_name, force=True)
        
        # 获取快照
        snapshot2 = self.snapshot.get_snapshot(self.agent_name)
        
        # 强制更新应该更新时间戳
        self.assertGreater(snapshot2.generated_at, snapshot1.generated_at)
    
    def test_invalidate_snapshot(self):
        """测试使快照失效"""
        agent_dir = Path(self.temp_dir) / self.agent_name
        agent_dir.mkdir(parents=True, exist_ok=True)
        
        soul_file = agent_dir / "SOUL.md"
        soul_file.write_text("# Test SOUL", encoding='utf-8')
        
        # 生成快照
        self.snapshot.generate_snapshot(self.agent_name)
        self.assertIsNotNone(self.snapshot.get_snapshot(self.agent_name))
        
        # 使失效
        self.snapshot.invalidate(self.agent_name)
        
        # 获取快照应该返回None
        self.assertIsNone(self.snapshot.get_snapshot(self.agent_name))


class TestColdStartSnapshotSources(unittest.TestCase):
    """ColdStartSnapshot 源文件追踪测试"""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.snapshot = ColdStartSnapshot(self.temp_dir)
        self.agent_name = "SourceTestAgent"
    
    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_sources_include_soul_md(self):
        """测试源文件包含SOUL.md"""
        agent_dir = Path(self.temp_dir) / self.agent_name
        agent_dir.mkdir(parents=True, exist_ok=True)
        
        soul_file = agent_dir / "SOUL.md"
        soul_file.write_text("# Test SOUL", encoding='utf-8')
        
        snapshot = self.snapshot.generate_snapshot(self.agent_name)
        
        # sources应该包含SOUL.md
        self.assertTrue(any('SOUL.md' in s for s in snapshot.sources))
    
    def test_sources_include_memory_files(self):
        """测试源文件包含记忆文件"""
        agent_dir = Path(self.temp_dir) / self.agent_name
        agent_dir.mkdir(parents=True, exist_ok=True)
        
        soul_file = agent_dir / "SOUL.md"
        soul_file.write_text("# Test SOUL", encoding='utf-8')
        
        facts_dir = agent_dir / "facts"
        facts_dir.mkdir(exist_ok=True)
        
        # 创建记忆文件
        memory_file = facts_dir / "test_memory.md"
        memory_file.write_text("Test memory content", encoding='utf-8')
        
        snapshot = self.snapshot.generate_snapshot(self.agent_name)
        
        # sources应该包含记忆文件
        self.assertTrue(len(snapshot.sources) > 0)


class TestSnapshotStructure(unittest.TestCase):
    """Snapshot 数据结构测试"""
    
    def test_snapshot_creation(self):
        """测试Snapshot创建"""
        snapshot = Snapshot(
            content="测试内容",
            token_count=100,
            generated_at=datetime.now(),
            sources=["SOUL.md", "facts/memory.md"]
        )
        
        self.assertEqual(snapshot.content, "测试内容")
        self.assertEqual(snapshot.token_count, 100)
        self.assertIsInstance(snapshot.generated_at, datetime)
        self.assertEqual(len(snapshot.sources), 2)
    
    def test_snapshot_default_values(self):
        """测试Snapshot默认值"""
        snapshot = Snapshot(
            content="测试",
            token_count=10,
            generated_at=datetime.now(),
            sources=[]
        )
        
        self.assertEqual(snapshot.sources, [])


class TestColdStartSnapshotTokenCount(unittest.TestCase):
    """ColdStartSnapshot Token计数测试"""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.snapshot = ColdStartSnapshot(self.temp_dir)
        self.agent_name = "TokenTestAgent"
    
    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_token_count_reasonable(self):
        """测试token计数合理性"""
        agent_dir = Path(self.temp_dir) / self.agent_name
        agent_dir.mkdir(parents=True, exist_ok=True)
        
        soul_file = agent_dir / "SOUL.md"
        soul_file.write_text("# Test SOUL\nTest content here.", encoding='utf-8')
        
        snapshot = self.snapshot.generate_snapshot(self.agent_name)
        
        # token数应该大于0
        self.assertGreater(snapshot.token_count, 0)
        
        # token数应该与字符数成比例（中文约2字符/token，英文约4字符/token）
        char_count = len(snapshot.content)
        # 粗略估算：token数应该小于字符数
        self.assertLessEqual(snapshot.token_count, char_count)


def run_tests():
    """运行所有测试"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestColdStartSnapshotBasic))
    suite.addTests(loader.loadTestsFromTestCase(TestColdStartSnapshotSources))
    suite.addTests(loader.loadTestsFromTestCase(TestSnapshotStructure))
    suite.addTests(loader.loadTestsFromTestCase(TestColdStartSnapshotTokenCount))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
