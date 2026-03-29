"""
Unit tests for Hook System
Tests: HookManager, HookStore, LearningLogger
"""
import pytest
import asyncio
import tempfile
from pathlib import Path
from datetime import datetime

# Import from anima_aios
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "anima_aios"))

from core.hook_store import HookStore, HookTrigger, Priority as HookPriority, HookMetadata, HookExecution
from core.hook_manager import HookManager
from core.learning_logger import LearningLogger, LearningEntry, LearningCategory, Priority as LearningPriority


class TestHookStore:
    """Test HookStore functionality"""
    
    @pytest.fixture
    def store(self, tmp_path):
        """Create temporary HookStore for testing"""
        db_path = tmp_path / "test_hooks.db"
        return HookStore(db_path)
    
    def test_save_and_get_hook(self, store):
        """Test saving and retrieving hook metadata"""
        metadata = HookMetadata(
            name="test_hook",
            description="Test hook description",
            trigger=HookTrigger.PRE_EXECUTE,
            priority=HookPriority.HIGH,
            enabled=True
        )
        
        store.save_hook("test_hook", metadata)
        
        # Retrieve
        result = store.get_hook("test_hook")
        
        assert result is not None
        assert result["name"] == "test_hook"
        assert result["description"] == "Test hook description"
        assert result["trigger"] == "pre_execute"
        assert result["priority"] == 1
        assert result["enabled"] is True
    
    def test_get_all_hooks(self, store):
        """Test retrieving all hooks"""
        # Save multiple hooks
        for i in range(3):
            metadata = HookMetadata(
                name=f"hook_{i}",
                description=f"Hook {i}",
                trigger=HookTrigger.POST_EXECUTE,
                priority=HookPriority(i % 4)
            )
            store.save_hook(f"hook_{i}", metadata)
        
        hooks = store.get_all_hooks()
        
        assert len(hooks) == 3
    
    def test_delete_hook(self, store):
        """Test deleting a hook"""
        metadata = HookMetadata(
            name="to_delete",
            description="Will be deleted",
            trigger=HookTrigger.ON_ERROR,
            priority=HookPriority.MEDIUM
        )
        store.save_hook("to_delete", metadata)
        
        # Verify exists
        assert store.hook_exists("to_delete") is True
        
        # Delete
        store.delete_hook("to_delete")
        
        # Verify deleted
        assert store.hook_exists("to_delete") is False
    
    def test_update_hook_status(self, store):
        """Test enabling/disabling hooks"""
        metadata = HookMetadata(
            name="toggle_test",
            description="Toggle test",
            trigger=HookTrigger.PRE_EXECUTE,
            enabled=True
        )
        store.save_hook("toggle_test", metadata)
        
        # Disable
        store.update_hook_status("toggle_test", False)
        
        result = store.get_hook("toggle_test")
        assert result["enabled"] is False
        
        # Re-enable
        store.update_hook_status("toggle_test", True)
        
        result = store.get_hook("toggle_test")
        assert result["enabled"] is True
    
    def test_save_execution(self, store):
        """Test saving hook execution records"""
        metadata = HookMetadata(
            name="exec_test",
            description="Execution test",
            trigger=HookTrigger.POST_EXECUTE
        )
        store.save_hook("exec_test", metadata)
        
        # Save execution
        execution = HookExecution(
            hook_id="exec_test",
            task_id="task_001",
            status="success",
            duration_ms=125.5
        )
        store.save_execution(execution)
        
        # Get stats
        stats = store.get_hook_stats("exec_test")
        
        assert stats["total"] == 1
        assert stats["success"] == 1
        assert stats["failed"] == 0
        assert stats["avg_duration_ms"] == 125.5


class TestHookManager:
    """Test HookManager functionality"""
    
    @pytest.fixture
    def manager(self, tmp_path):
        """Create temporary HookManager for testing"""
        config_dir = tmp_path / "config"
        return HookManager(config_dir=config_dir)
    
    def test_register_hook(self, manager):
        """Test registering a hook"""
        manager.register_hook(
            name="test_hook",
            description="Test hook",
            trigger=HookTrigger.PRE_EXECUTE,
            priority=HookPriority.HIGH
        )
        
        assert "test_hook" in manager.registered_hooks
        metadata = manager.registered_hooks["test_hook"]
        assert metadata.trigger == HookTrigger.PRE_EXECUTE
        assert metadata.priority == HookPriority.HIGH
    
    def test_enable_disable_hook(self, manager):
        """Test enabling/disabling hooks"""
        manager.register_hook(
            name="toggle_hook",
            description="Toggle test",
            trigger=HookTrigger.POST_EXECUTE
        )
        
        # Disable
        result = manager.disable_hook("toggle_hook")
        assert result is True
        assert manager.registered_hooks["toggle_hook"].enabled is False
        
        # Enable
        result = manager.enable_hook("toggle_hook")
        assert result is True
        assert manager.registered_hooks["toggle_hook"].enabled is True
    
    def test_unregister_hook(self, manager):
        """Test unregistering a hook"""
        manager.register_hook(
            name="remove_hook",
            description="Will be removed",
            trigger=HookTrigger.ON_ERROR
        )
        
        # Unregister
        result = manager.unregister_hook("remove_hook")
        assert result is True
        assert "remove_hook" not in manager.registered_hooks
    
    def test_get_hooks_by_trigger(self, manager):
        """Test getting hooks by trigger type"""
        manager.register_hook(
            name="pre_hook1",
            description="Pre hook 1",
            trigger=HookTrigger.PRE_EXECUTE
        )
        manager.register_hook(
            name="pre_hook2",
            description="Pre hook 2",
            trigger=HookTrigger.PRE_EXECUTE
        )
        manager.register_hook(
            name="post_hook",
            description="Post hook",
            trigger=HookTrigger.POST_EXECUTE
        )
        
        pre_hooks = manager.get_hooks_by_trigger(HookTrigger.PRE_EXECUTE)
        
        assert len(pre_hooks) == 3  # pre_hook1, pre_hook2 + builtin auth_check
    
    @pytest.mark.asyncio
    async def test_execute_pre_hooks(self, manager):
        """Test executing PRE_EXECUTE hooks"""
        executed = []
        
        async def test_func(context):
            executed.append(context)
        
        manager.register_hook(
            name="test_pre_hook",
            description="Test pre hook",
            trigger=HookTrigger.PRE_EXECUTE,
            func=test_func
        )
        
        context = {"task_id": "test_001", "action": "write"}
        result = await manager.execute_pre_hooks(context)
        
        assert result is True
        assert len(executed) == 1
        assert executed[0]["task_id"] == "test_001"
    
    @pytest.mark.asyncio
    async def test_execute_post_hooks(self, manager):
        """Test executing POST_EXECUTE hooks"""
        executed = []
        
        async def test_func(context):
            executed.append(context)
        
        manager.register_hook(
            name="test_post_hook",
            description="Test post hook",
            trigger=HookTrigger.POST_EXECUTE,
            func=test_func
        )
        
        context = {"task_id": "test_002", "action": "edit"}
        await manager.execute_post_hooks(context)
        
        assert len(executed) == 1
        assert executed[0]["task_id"] == "test_002"
    
    @pytest.mark.asyncio
    async def test_execute_error_hooks(self, manager):
        """Test executing ON_ERROR hooks"""
        error_handler_calls = []
        
        async def error_func(context):
            error_handler_calls.append(context)
        
        manager.register_hook(
            name="test_error_hook",
            description="Test error hook",
            trigger=HookTrigger.ON_ERROR,
            func=error_func
        )
        
        context = {"task_id": "test_003"}
        error = ValueError("Test error")
        
        await manager.execute_error_hooks(context, error)
        
        assert len(error_handler_calls) == 1
        assert error_handler_calls[0]["error"] == "Test error"
        assert error_handler_calls[0]["error_type"] == "ValueError"
    
    @pytest.mark.asyncio
    async def test_hook_priority_ordering(self, manager):
        """Test that hooks execute in priority order"""
        execution_order = []
        
        async def low_priority(context):
            execution_order.append("low")
        
        async def high_priority(context):
            execution_order.append("high")
        
        async def critical_priority(context):
            execution_order.append("critical")
        
        # Register in reverse order
        manager.register_hook(
            name="low_priority",
            description="Low priority",
            trigger=HookTrigger.PRE_EXECUTE,
            priority=HookPriority.LOW,
            func=low_priority
        )
        manager.register_hook(
            name="high_priority",
            description="High priority",
            trigger=HookTrigger.PRE_EXECUTE,
            priority=HookPriority.HIGH,
            func=high_priority
        )
        manager.register_hook(
            name="critical_priority",
            description="Critical priority",
            trigger=HookTrigger.PRE_EXECUTE,
            priority=HookPriority.CRITICAL,
            func=critical_priority
        )
        
        context = {"task_id": "priority_test"}
        await manager.execute_pre_hooks(context)
        
        # Should be ordered: critical, high, low (then builtin auth_check)
        assert execution_order[0] == "critical"
        assert execution_order[1] == "high"
        assert execution_order[2] == "low"
    
    def test_list_hooks(self, manager):
        """Test listing all hooks"""
        manager.register_hook(
            name="list_test",
            description="List test",
            trigger=HookTrigger.POST_EXECUTE
        )
        
        hooks = manager.list_hooks()
        
        assert len(hooks) > 0
        hook_names = [h["name"] for h in hooks]
        assert "list_test" in hook_names


class TestLearningLogger:
    """Test LearningLogger functionality"""
    
    @pytest.fixture
    def logger(self, tmp_path):
        """Create temporary LearningLogger for testing"""
        base_path = tmp_path / "learnings"
        return LearningLogger(base_path=base_path)
    
    def test_log_entry(self, logger):
        """Test logging a learning entry"""
        entry = LearningEntry(
            category=LearningCategory.CORRECTION,
            summary="Test correction",
            details="This is a test correction",
            suggested_action="Fix the issue",
            priority=LearningPriority.HIGH,
            area="testing"
        )
        
        entry_id = logger.log(entry)
        
        assert entry_id is not None
        assert len(entry_id) > 0
    
    def test_log_correction(self, logger):
        """Test convenience method for logging corrections"""
        entry_id = logger.log_correction(
            summary="Fixed bug in memory sync",
            details="Memory was not being synced correctly",
            suggested_action="Use proper locking mechanism",
            area="memory"
        )
        
        assert entry_id is not None
        
        stats = logger.get_stats()
        assert stats["corrections"] >= 1
    
    def test_log_insight(self, logger):
        """Test logging insights"""
        entry_id = logger.log_insight(
            summary="Discovered efficient caching strategy",
            details="Using LRU cache for frequent lookups",
            suggested_action="Implement in production",
            area="performance"
        )
        
        assert entry_id is not None
        
        stats = logger.get_stats()
        assert stats["insights"] >= 1
    
    def test_sync_to_learnings_dir(self, logger):
        """Test syncing to .learnings/ directory"""
        entry = LearningEntry(
            category=LearningCategory.BEST_PRACTICE,
            summary="Use connection pooling",
            details="Database connections should be pooled"
        )
        
        logger.log(entry)
        
        # Check file was created in category directory
        category_dir = logger.learnings_compat_dir / "best_practice"
        files = list(category_dir.glob("*.md"))
        
        assert len(files) >= 1
    
    def test_get_stats(self, logger):
        """Test getting statistics"""
        # Log various entries
        logger.log_insight(summary="Insight 1")
        logger.log_insight(summary="Insight 2")
        logger.log_correction(summary="Correction 1")
        logger.log_error(summary="Error 1")
        
        stats = logger.get_stats()
        
        assert stats["total"] == 4
        assert stats["insights"] == 2
        assert stats["corrections"] == 1
        assert stats["errors"] == 1
    
    def test_search(self, logger):
        """Test searching entries"""
        logger.log_insight(
            summary="Use async for I/O operations",
            details="Async improves throughput"
        )
        logger.log_correction(
            summary="Fix memory leak",
            details="Memory was not released"
        )
        
        results = logger.search("async")
        
        assert len(results) >= 1
        assert "async" in results[0].summary.lower()
    
    def test_get_recent_entries(self, logger):
        """Test getting recent entries"""
        for i in range(5):
            logger.log_insight(summary=f"Insight {i}")
        
        entries = logger.get_recent_entries(limit=3)
        
        assert len(entries) == 3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
