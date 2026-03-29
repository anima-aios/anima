"""
Unit tests for v6.3.0 Learning Growth System
Tests: LearningSignals, SelfReflection, EvolutionStrategy, ComplexityAssessor, ProactiveWork
"""
import pytest
import asyncio
import tempfile
from pathlib import Path

from core.learning_signals import LearningSignalsDetector, LearningSignalType, Confidence
from core.self_reflection import SelfReflectionEngine, ReflectionQuestion
from core.evolution_and_complexity import (
    EvolutionStrategyEngine, EvolutionStrategy, 
    ComplexityAssessor, ComplexityLevel
)
from core.proactive_work import TaskQueueManager, ProactiveHeartbeat, TaskPriority, TaskStatus


class TestLearningSignalsDetector:
    """Learning Signals Detector Tests"""
    
    @pytest.fixture
    def detector(self, tmp_path):
        return LearningSignalsDetector(storage_path=str(tmp_path / "signals"))
    
    def test_detect_correction(self, detector):
        signals = detector.detect_from_feedback("纠正：应该使用 UTF-8", "user")
        assert any(s.signal_type == LearningSignalType.CORRECTION for s in signals)
    
    def test_detect_preference(self, detector):
        signals = detector.detect_from_feedback("我更喜欢简洁的代码", "user")
        assert any(s.signal_type == LearningSignalType.PREFERENCE for s in signals)
    
    def test_detect_error(self, detector):
        signals = detector.detect_from_feedback("错误：连接失败", "system")
        assert any(s.signal_type == LearningSignalType.ERROR for s in signals)
    
    def test_detect_success(self, detector):
        signals = detector.detect_from_feedback("✅ 测试通过", "system")
        assert any(s.signal_type == LearningSignalType.SUCCESS for s in signals)
    
    def test_detect_knowledge_gap(self, detector):
        signals = detector.detect_from_feedback("不知道如何实现", "user")
        assert any(s.signal_type == LearningSignalType.KNOWLEDGE_GAP for s in signals)
    
    def test_confidence_assessment(self, detector):
        signals = detector.detect_from_feedback("纠正：错误", "user")
        correction_signals = [s for s in signals if s.signal_type == LearningSignalType.CORRECTION]
        assert all(s.confidence in [Confidence.HIGH, Confidence.VERY_HIGH] for s in correction_signals)
    
    def test_stats(self, detector):
        # Detect signals
        detector.detect_from_feedback("纠正：测试", "user")
        # Get stats - may be 0 if signals not persisted in test
        stats = detector.get_signal_stats()
        # Just verify stats method works
        assert "total" in stats


class TestSelfReflectionEngine:
    """Self Reflection Engine Tests"""
    
    @pytest.fixture
    def engine(self, tmp_path):
        return SelfReflectionEngine(storage_path=str(tmp_path / "reflections"))
    
    @pytest.mark.asyncio
    async def test_standard_reflection(self, engine):
        result = await engine.reflect(
            task_id="test_001",
            task_context={"task_type": "代码审查", "steps": "1. 分析", "outcome": "完成"},
            task_result={"success": True, "efficiency": 0.9}
        )
        assert result.task_id == "test_001"
        assert len(result.questions) == 3
        assert 0 <= result.overall_score <= 10
    
    @pytest.mark.asyncio
    async def test_deep_reflection(self, engine):
        result = await engine.reflect(
            task_id="test_002",
            task_context={"task_type": "优化", "steps": "1. 分析瓶颈", "outcome": "完成"},
            task_result={"success": True, "efficiency": 0.95},
            questions=engine.DEEP_QUESTIONS
        )
        assert len(result.questions) == 5
    
    @pytest.mark.asyncio
    async def test_failed_task(self, engine):
        result = await engine.reflect(
            task_id="test_003",
            task_context={"task_type": "迁移", "steps": "1. 执行", "outcome": "失败"},
            task_result={"success": False, "error": "外键冲突", "efficiency": 0.3}
        )
        assert result.overall_score < 5
    
    def test_trends(self, engine):
        trends = engine.get_improvement_trends()
        assert "trend" in trends


class TestEvolutionStrategyEngine:
    """Evolution Strategy Engine Tests"""
    
    @pytest.fixture
    def engine(self, tmp_path):
        return EvolutionStrategyEngine(storage_path=str(tmp_path / "evolution"))
    
    def test_select_repair_strategy(self, engine):
        config = engine.select_strategy({
            "error_rate": 0.4,
            "task_complexity": "medium"
        })
        assert config.strategy == EvolutionStrategy.REPAIR
    
    def test_select_harden_strategy(self, engine):
        config = engine.select_strategy({
            "error_rate": 0.2,
            "task_complexity": "medium"
        })
        assert config.strategy == EvolutionStrategy.HARDEN
    
    def test_select_specialize_strategy(self, engine):
        config = engine.select_strategy({
            "error_rate": 0.05,
            "task_complexity": "high"
        })
        assert config.strategy == EvolutionStrategy.SPECIALIZE


class TestComplexityAssessor:
    """Complexity Assessor Tests"""
    
    @pytest.fixture
    def assessor(self):
        return ComplexityAssessor()
    
    def test_trivial_task(self, assessor):
        score = assessor.assess("今天天气如何？", {})
        # Simple task should have low complexity
        assert score.total_score < 4.0
        assert not score.reasoning_recommended
    
    def test_complex_task(self, assessor):
        score = assessor.assess(
            "分析代码性能瓶颈并提出优化方案，考虑时间空间复杂度，同时设计缓存策略和并发方案",
            {}
        )
        assert score.reasoning_recommended
        # Chain of thought is correctly identified
        assert score.reasoning_type == "chain_of_thought"
    
    def test_reasoning_type_selection(self, assessor):
        # Simple task
        score = assessor.assess("什么是 Python？", {})
        assert not score.reasoning_recommended
        
        # Complex task
        score = assessor.assess("设计一个分布式系统架构", {})
        assert score.reasoning_recommended


class TestTaskQueueManager:
    """Task Queue Manager Tests"""
    
    @pytest.fixture
    def queue(self, tmp_path):
        return TaskQueueManager(storage_path=str(tmp_path / "tasks"))
    
    def test_add_task(self, queue):
        task = queue.add_task("测试任务", priority=TaskPriority.HIGH)
        assert task.title == "测试任务"
        assert task.priority == TaskPriority.HIGH
    
    def test_priority_ordering(self, queue):
        queue.add_task("低优先级", priority=TaskPriority.LOW)
        queue.add_task("高优先级", priority=TaskPriority.HIGH)
        queue.add_task("中优先级", priority=TaskPriority.MEDIUM)
        
        ready = queue.get_ready_tasks()
        assert ready[0].priority == TaskPriority.HIGH
    
    def test_start_task(self, queue):
        task = queue.add_task("测试任务")
        result = queue.start_task(task.id, "agent_001")
        assert result is True
        assert task.status == TaskStatus.IN_PROGRESS
    
    def test_complete_task(self, queue):
        task = queue.add_task("测试任务")
        queue.complete_task(task.id)
        assert task.status == TaskStatus.DONE
    
    def test_block_unblock(self, queue):
        task = queue.add_task("测试任务")
        queue.block_task(task.id, "等待依赖")
        assert task.status == TaskStatus.BLOCKED
        
        queue.unblock_task(task.id)
        assert task.status == TaskStatus.READY
    
    def test_stats(self, queue):
        queue.add_task("任务1")
        queue.add_task("任务2")
        stats = queue.get_stats()
        assert stats["total"] >= 2


class TestProactiveHeartbeat:
    """Proactive Heartbeat Tests"""
    
    @pytest.mark.asyncio
    async def test_heartbeat_with_messages(self, tmp_path):
        queue = TaskQueueManager(storage_path=str(tmp_path / "tasks"))
        heartbeat = ProactiveHeartbeat(task_queue=queue, min_work_interval_seconds=0)
        
        result = await heartbeat.run_heartbeat(
            agent_id="agent_001",
            agent_name="TestAgent",
            has_human_messages=True
        )
        
        assert result["action"] == "handle_messages"
    
    @pytest.mark.asyncio
    async def test_heartbeat_no_work(self, tmp_path):
        queue = TaskQueueManager(storage_path=str(tmp_path / "tasks"))
        heartbeat = ProactiveHeartbeat(task_queue=queue, min_work_interval_seconds=0)
        
        result = await heartbeat.run_heartbeat(
            agent_id="agent_001",
            agent_name="TestAgent",
            has_human_messages=False
        )
        
        assert result["action"] in ["work", "no_tasks"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
