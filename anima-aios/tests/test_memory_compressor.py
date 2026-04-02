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
Anima-AIOS v6.4.0 - Memory Compressor Tests

测试 5 步压缩流程的核心功能
"""

import sys
import unittest
import tempfile
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, Generator
from datetime import datetime

# 添加核心模块路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'core'))

from memory_compressor import (
    MemoryCompressor, 
    CompressResult, 
    Chunk,
    CompressionLevel,
    ContentType
)


class TestMemoryCompressorBasic(unittest.TestCase):
    """MemoryCompressor 基础功能测试"""
    
    def setUp(self):
        """测试前准备"""
        self.compressor = MemoryCompressor()
        
        # 测试数据
        self.sample_chat = """
        用户：你好，我想了解一下你们的产品的价格。
        助手：您好！我们的产品有三个套餐：
        助手：1.基础版 - 免费
        助手：2.专业版 - 每月29美元
        助手：3.企业版 - 每月99美元
        用户：谢谢，我再想想。
        助手：不客气，有问题随时问我。
        """
        
        self.sample_code = """
        def hello_world():
            # 这是一个简单的问候函数
            print("Hello, World!")
            
        def add(a, b):
            # 这是一个加法函数
            return a + b
            
        # 主程序
        if __name__ == "__main__":
            hello_world()
            result = add(1, 2)
            print(f"1 + 2 = {result}")
        """
        
        self.sample_log = """
        [2024-01-01 10:00:00] INFO: Server started on port 8080
        [2024-01-01 10:00:01] DEBUG: Loading configuration from /etc/app/config.yaml
        [2024-01-01 10:00:02] INFO: Database connection established
        [2024-01-01 10:00:03] WARN: Cache miss for key: user_session_123
        [2024-01-01 10:00:04] ERROR: Failed to connect to external API: timeout
        [2024-01-01 10:00:05] INFO: Retrying connection (attempt 1/3)
        [2024-01-01 10:00:06] INFO: External API connection successful
        """
        
        self.sample_text = """
        人工智能（Artificial Intelligence，AI）是计算机科学的一个分支，
        致力于开发能够执行通常需要人类智能的任务的计算机系统。
        
        机器学习是人工智能的一个子领域，专注于开发能够从数据中
        自动学习和改进的算法。深度学习则是机器学习的一个分支，
        使用多层神经网络来处理复杂的模式识别任务。
        
        自然语言处理（NLP）使计算机能够理解、解释和生成人类语言。
        计算机视觉则使计算机能够理解和处理图像和视频。
        """

    def test_compress_light_level_chat(self):
        """测试 light 压缩级别 - 对话内容"""
        result = self.compressor.compress(
            text=self.sample_chat,
            level="light",
            content_type="chat"
        )
        
        self.assertIsInstance(result, CompressResult)
        self.assertGreater(result.original_length, 0)
        self.assertGreater(result.compressed_length, 0)
        self.assertLess(result.compressed_length, result.original_length)
        self.assertGreaterEqual(result.compression_ratio, 0.0)
        self.assertLessEqual(result.compression_ratio, 1.0)
    
    def test_compress_light_level_code(self):
        """测试 light 压缩级别 - 代码内容"""
        result = self.compressor.compress(
            text=self.sample_code,
            level="light",
            content_type="code"
        )
        
        self.assertIsInstance(result, CompressResult)
        # light 级别应该保留所有内容，只删空行和注释
        # 代码结构应该保留
        self.assertIn("def hello_world", result.compressed_text)
        self.assertIn("def add", result.compressed_text)
    
    def test_compress_medium_level(self):
        """测试 medium 压缩级别"""
        result = self.compressor.compress(
            text=self.sample_chat,
            level="medium",
            content_type="chat"
        )
        
        self.assertIsInstance(result, CompressResult)
        self.assertGreater(result.compression_ratio, 0.0)
        # medium 应该有去重
        self.assertGreaterEqual(result.deduped_pairs, 0)
    
    def test_compress_aggressive_level(self):
        """测试 aggressive 压缩级别"""
        result = self.compressor.compress(
            text=self.sample_log,
            level="aggressive",
            content_type="log"
        )
        
        self.assertIsInstance(result, CompressResult)
        # aggressive 级别应该保留更少内容
        self.assertIn(result.metadata.get("level"), ["aggressive"])
    
    def test_compress_auto_content_type(self):
        """测试自动检测内容类型"""
        result = self.compressor.compress(
            text=self.sample_code,
            level="medium",
            content_type="auto"
        )
        
        self.assertIsInstance(result, CompressResult)
        # 自动检测应该能识别代码类型
        self.assertIn(result.metadata.get("content_type"), ["code", "auto"])
    
    def test_compression_ratio_calculation(self):
        """测试压缩比计算"""
        result = self.compressor.compress(
            text=self.sample_text * 3,
            level="medium",
            content_type="text"
        )
        
        expected_ratio = result.compressed_length / result.original_length
        self.assertAlmostEqual(result.compression_ratio, expected_ratio, places=4)
    
    def test_empty_input(self):
        """测试空输入"""
        result = self.compressor.compress(
            text="",
            level="medium",
            content_type="text"
        )
        
        self.assertEqual(result.original_length, 0)
        self.assertEqual(result.compressed_length, 0)
        self.assertEqual(result.compressed_text, "")
        self.assertEqual(result.compression_ratio, 0.0)
    
    def test_very_short_input(self):
        """测试非常短的输入"""
        result = self.compressor.compress(
            text="你好",
            level="light",
            content_type="chat"
        )
        
        self.assertIsInstance(result, CompressResult)
        self.assertGreater(result.original_length, 0)


class TestMemoryCompressorContentTypes(unittest.TestCase):
    """MemoryCompressor 内容类型测试"""
    
    def setUp(self):
        self.compressor = MemoryCompressor()
    
    def test_content_type_chat(self):
        """测试对话内容类型"""
        chat_text = """
        用户：今天天气怎么样？
        助手：今天天气晴朗，气温20-25度。
        用户：适合出门吗？
        助手：非常适合，建议多出门活动。
        """
        result = self.compressor.compress(chat_text, level="medium", content_type="chat")
        
        self.assertIsInstance(result, CompressResult)
        # 对话内容中应该保留关键信息
        self.assertIsNotNone(result.compressed_text)
    
    def test_content_type_code(self):
        """测试代码内容类型"""
        code_text = """
        class MyClass:
            def __init__(self, name):
                self.name = name
            
            def greet(self):
                return f"Hello, {self.name}!"
        """
        result = self.compressor.compress(code_text, level="medium", content_type="code")
        
        self.assertIsInstance(result, CompressResult)
        # 代码应该保留关键字
        self.assertIn("class", result.compressed_text)
        self.assertIn("def", result.compressed_text)
    
    def test_content_type_log(self):
        """测试日志内容类型"""
        log_text = """
        [2024-01-01 10:00:00] INFO: Application started
        [2024-01-01 10:00:01] DEBUG: Loading config
        [2024-01-01 10:00:02] INFO: Config loaded successfully
        [2024-01-01 10:00:03] WARN: Cache miss
        [2024-01-01 10:00:04] ERROR: Connection failed
        [2024-01-01 10:00:05] INFO: Retrying...
        """
        result = self.compressor.compress(log_text, level="medium", content_type="log")
        
        self.assertIsInstance(result, CompressResult)
        # 日志应该保留错误级别日志
        self.assertIn("ERROR", result.compressed_text)
    
    def test_content_type_text(self):
        """测试纯文本内容类型"""
        text = "这是一段普通的文本内容，没有任何特殊格式。"
        result = self.compressor.compress(text, level="medium", content_type="text")
        
        self.assertIsInstance(result, CompressResult)
        self.assertIsNotNone(result.compressed_text)


class TestMemoryCompressorStreaming(unittest.TestCase):
    """MemoryCompressor 流式压缩测试"""
    
    def setUp(self):
        self.compressor = MemoryCompressor()
        self.long_text = """
        用户：我想学习编程
        助手：好的，请问您想学习什么编程语言？
        用户：Python
        助手：Python是一门非常适合初学者的编程语言。我建议您从基础开始：
        助手：1. 安装Python环境
        助手：2. 学习变量和数据类型
        助手：3. 学习控制流程（if、for、while）
        助手：4. 学习函数
        助手：5. 练习编写小程序
        用户：谢谢，我会试试的。
        助手：不客气，祝您学习顺利！
        """ * 10  # 重复多次以确保有足够的分块
    
    def test_compress_streaming_returns_generator(self):
        """测试流式压缩返回生成器"""
        result_gen = self.compressor.compress_streaming(
            text=self.long_text,
            level="medium"
        )
        
        # 应该返回生成器
        self.assertTrue(hasattr(result_gen, '__iter__'))
        self.assertTrue(hasattr(result_gen, '__next__'))
    
    def test_compress_streaming_progress_callback(self):
        """测试流式压缩进度回调"""
        progress_steps = []
        
        def callback(step_name, step_data):
            progress_steps.append((step_name, step_data))
        
        result_gen = self.compressor.compress_streaming(
            text=self.long_text,
            level="medium",
            callback=callback
        )
        
        # 消费生成器
        results = list(result_gen)
        
        # 应该有多步处理
        self.assertGreater(len(progress_steps), 0)
        # 回调应该被调用多次（每步一次）
        self.assertGreaterEqual(len(progress_steps), 5)
    
    def test_compress_streaming_all_steps(self):
        """测试流式压缩所有步骤"""
        results = list(self.compressor.compress_streaming(
            text=self.long_text,
            level="medium"
        ))
        
        # 应该返回5步：chunk, dedupe, filter, distill, output
        self.assertEqual(len(results), 5)
        
        # 验证每步的结构
        step_names = [r['step'] for r in results]
        self.assertIn('chunk', step_names)
        self.assertIn('dedupe', step_names)
        self.assertIn('filter', step_names)
        self.assertIn('distill', step_names)
        self.assertIn('output', step_names)
        
        # output步骤应该包含text
        output_step = next(r for r in results if r['step'] == 'output')
        self.assertIn('text', output_step['data'])
        self.assertIsInstance(output_step['data']['text'], str)


class TestMemoryCompressorAnalyzePotential(unittest.TestCase):
    """MemoryCompressor 压缩潜力分析测试"""
    
    def setUp(self):
        self.compressor = MemoryCompressor()
        self.long_text = """
        用户：我想学习编程
        助手：好的，请问您想学习什么编程语言？
        用户：Python
        助手：Python是一门非常适合初学者的编程语言。我建议您从基础开始：
        助手：1. 安装Python环境
        助手：2. 学习变量和数据类型
        助手：3. 学习控制流程（if、for、while）
        助手：4. 学习函数
        助手：5. 练习编写小程序
        用户：谢谢，我会试试的。
        助手：不客气，祝您学习顺利！
        """ * 10
    
    def test_analyze_potential_returns_dict(self):
        """测试分析潜力返回字典"""
        result = self.compressor.analyze_potential("测试文本内容")
        
        self.assertIsInstance(result, dict)
    
    def test_analyze_potential_contains_ratio(self):
        """测试分析结果包含压缩比预估"""
        result = self.compressor.analyze_potential(self.long_text)
        
        self.assertIn('estimated_compression_ratio', result)
        ratio_dict = result['estimated_compression_ratio']
        self.assertIn('medium', ratio_dict)
    
    def test_analyze_potential_long_text(self):
        """测试分析长文本"""
        long = "测试内容 " * 1000
        result = self.compressor.analyze_potential(long)
        
        self.assertIn('estimated_compression_ratio', result)
        self.assertGreater(result['original_length'], 0)
        self.assertGreater(result['estimated_tokens'], 0)


class TestMemoryCompressorEdgeCases(unittest.TestCase):
    """MemoryCompressor 边界情况测试"""
    
    def setUp(self):
        self.compressor = MemoryCompressor()
        self.long_text = """
        用户：我想学习编程
        助手：好的，请问您想学习什么编程语言？
        用户：Python
        助手：Python是一门非常适合初学者的编程语言。我建议您从基础开始：
        助手：1. 安装Python环境
        助手：2. 学习变量和数据类型
        助手：3. 学习控制流程（if、for、while）
        助手：4. 学习函数
        助手：5. 练习编写小程序
        用户：谢谢，我会试试的。
        助手：不客气，祝您学习顺利！
        """ * 10
    
    def test_special_characters(self):
        """测试特殊字符"""
        special_text = """
        !@#$%^&*()_+-=[]{}|;':",./<>?
        中文特殊字符：你好世界
        Emoji：😀🎉🚀
        Unicode：\u00e9\u00e8\u00ea
        """
        result = self.compressor.compress(special_text, level="light", content_type="text")
        
        self.assertIsInstance(result, CompressResult)
        self.assertGreater(result.original_length, 0)
    
    def test_newlines_and_whitespace(self):
        """测试换行和空白字符"""
        whitespace_text = """
        
        
        文本内容
        
        
        更多内容
        
        """
        result = self.compressor.compress(whitespace_text, level="light", content_type="text")
        
        self.assertIsInstance(result, CompressResult)
        self.assertLess(result.compressed_length, result.original_length)
    
    def test_unicode_text(self):
        """测试Unicode文本"""
        unicode_text = "中文内容 English Content 日本語 한국어"
        result = self.compressor.compress(unicode_text, level="medium", content_type="text")
        
        self.assertIsInstance(result, CompressResult)
        self.assertGreater(result.compressed_length, 0)
    
    def test_invalid_level_raises_error(self):
        """测试无效的压缩级别抛出错误"""
        with self.assertRaises(ValueError):
            self.compressor.compress("测试", level="invalid_level", content_type="text")
    
    def test_invalid_content_type_raises_error(self):
        """测试无效的内容类型抛出错误"""
        with self.assertRaises(ValueError):
            self.compressor.compress("测试", level="medium", content_type="invalid_type")


class TestMemoryCompressorMetadata(unittest.TestCase):
    """MemoryCompressor 元数据测试"""
    
    def setUp(self):
        self.compressor = MemoryCompressor()
        self.long_text = """
        用户：我想学习编程
        助手：好的，请问您想学习什么编程语言？
        用户：Python
        助手：Python是一门非常适合初学者的编程语言。我建议您从基础开始：
        助手：1. 安装Python环境
        助手：2. 学习变量和数据类型
        助手：3. 学习控制流程（if、for、while）
        助手：4. 学习函数
        助手：5. 练习编写小程序
        用户：谢谢，我会试试的。
        助手：不客气，祝您学习顺利！
        """ * 10
    
    def test_metadata_contains_processing_info(self):
        """测试元数据包含处理信息"""
        result = self.compressor.compress(
            text=self.long_text,
            level="medium",
            content_type="chat"
        )
        
        self.assertIsInstance(result.metadata, dict)
        self.assertIn('level', result.metadata)
        self.assertIn('content_type', result.metadata)
    
    def test_metadata_contains_content_type(self):
        """测试元数据包含内容类型"""
        result = self.compressor.compress(
            text=self.long_text,
            level="medium",
            content_type="auto"
        )
        
        self.assertIn('content_type', result.metadata)
        self.assertIsNotNone(result.metadata['content_type'])
    
    def test_metadata_contains_distill_count(self):
        """测试元数据包含distill_count"""
        result = self.compressor.compress(
            text=self.long_text,
            level="medium",
            content_type="chat"
        )
        
        self.assertIn('distill_count', result.metadata)


class TestChunkStructure(unittest.TestCase):
    """分块结构测试"""
    
    def test_chunk_has_required_fields(self):
        """测试Chunk有必需字段"""
        chunk = Chunk(
            id="test_1",
            content="测试内容",
            start_pos=0,
            end_pos=10,
            tokens=5,
            importance=0.8
        )
        
        self.assertEqual(chunk.id, "test_1")
        self.assertEqual(chunk.content, "测试内容")
        self.assertEqual(chunk.start_pos, 0)
        self.assertEqual(chunk.end_pos, 10)
        self.assertEqual(chunk.tokens, 5)
        self.assertEqual(chunk.importance, 0.8)
        self.assertFalse(chunk.is_expired)
        self.assertIsNone(chunk.duplicate_of)
    
    def test_chunk_optional_fields(self):
        """测试Chunk可选字段"""
        chunk = Chunk(
            id="test_2",
            content="重复内容",
            start_pos=0,
            end_pos=10,
            tokens=5,
            importance=0.5,
            is_expired=True,
            duplicate_of="test_1"
        )
        
        self.assertTrue(chunk.is_expired)
        self.assertEqual(chunk.duplicate_of, "test_1")


class TestCompressionLevelEnum(unittest.TestCase):
    """CompressionLevel枚举测试"""
    
    def test_compression_level_values(self):
        """测试压缩级别枚举值"""
        self.assertEqual(CompressionLevel.LIGHT.value, "light")
        self.assertEqual(CompressionLevel.MEDIUM.value, "medium")
        self.assertEqual(CompressionLevel.AGGRESSIVE.value, "aggressive")
    
    def test_compression_level_from_string(self):
        """测试从字符串创建压缩级别"""
        self.assertEqual(CompressionLevel("light"), CompressionLevel.LIGHT)
        self.assertEqual(CompressionLevel("medium"), CompressionLevel.MEDIUM)
        self.assertEqual(CompressionLevel("aggressive"), CompressionLevel.AGGRESSIVE)


class TestContentTypeEnum(unittest.TestCase):
    """ContentType枚举测试"""
    
    def test_content_type_values(self):
        """测试内容类型枚举值"""
        self.assertEqual(ContentType.AUTO.value, "auto")
        self.assertEqual(ContentType.CHAT.value, "chat")
        self.assertEqual(ContentType.CODE.value, "code")
        self.assertEqual(ContentType.LOG.value, "log")
        self.assertEqual(ContentType.TEXT.value, "text")


class TestCompressResultStructure(unittest.TestCase):
    """CompressResult数据结构测试"""
    
    def test_compress_result_creation(self):
        """测试CompressResult创建"""
        result = CompressResult(
            original_text="原始文本",
            compressed_text="压缩后文本",
            original_length=10,
            compressed_length=5,
            compression_ratio=0.5,
            chunks_count=2,
            deduped_pairs=1,
            filtered_count=1,
            metadata={"test": "value"}
        )
        
        self.assertEqual(result.original_text, "原始文本")
        self.assertEqual(result.compressed_text, "压缩后文本")
        self.assertEqual(result.original_length, 10)
        self.assertEqual(result.compressed_length, 5)
        self.assertEqual(result.compression_ratio, 0.5)
        self.assertEqual(result.chunks_count, 2)
        self.assertEqual(result.deduped_pairs, 1)
        self.assertEqual(result.filtered_count, 1)
        self.assertEqual(result.metadata["test"], "value")
    
    def test_compress_result_default_metadata(self):
        """测试CompressResult默认metadata"""
        result = CompressResult(
            original_text="原始",
            compressed_text="压缩",
            original_length=10,
            compressed_length=5,
            compression_ratio=0.5,
            chunks_count=1,
            deduped_pairs=0,
            filtered_count=0
        )
        
        self.assertEqual(result.metadata, {})


# 辅助长文本
TestMemoryCompressorStreaming.long_text = """
用户：我想学习编程
助手：好的，请问您想学习什么编程语言？
用户：Python
助手：Python是一门非常适合初学者的编程语言。我建议您从基础开始：
助手：1. 安装Python环境
助手：2. 学习变量和数据类型
助手：3. 学习控制流程（if、for、while）
助手：4. 学习函数
助手：5. 练习编写小程序
用户：谢谢，我会试试的。
助手：不客气，祝您学习顺利！
""" * 10


def run_tests():
    """运行所有测试"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestMemoryCompressorBasic))
    suite.addTests(loader.loadTestsFromTestCase(TestMemoryCompressorContentTypes))
    suite.addTests(loader.loadTestsFromTestCase(TestMemoryCompressorStreaming))
    suite.addTests(loader.loadTestsFromTestCase(TestMemoryCompressorAnalyzePotential))
    suite.addTests(loader.loadTestsFromTestCase(TestMemoryCompressorEdgeCases))
    suite.addTests(loader.loadTestsFromTestCase(TestMemoryCompressorMetadata))
    suite.addTests(loader.loadTestsFromTestCase(TestChunkStructure))
    suite.addTests(loader.loadTestsFromTestCase(TestCompressionLevelEnum))
    suite.addTests(loader.loadTestsFromTestCase(TestContentTypeEnum))
    suite.addTests(loader.loadTestsFromTestCase(TestCompressResultStructure))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
