# Anima AIOS v6.2.4 详细设计方案

**版本：** v6.2.4  
**主题：** Hook 系统基础设施 + 学习日志系统  
**日期：** 2026-03-29  
**负责人：** 清禾

---

## 📋 一、需求分析

### 1.1 背景

Anima AIOS v6.2.3 已完成文档透明度和环境变量统一。v6.2.4 将建立 Hook 系统基础设施和学习日志系统，为 v6.3.x 的自进化能力奠定基础。

### 1.2 问题陈述

**当前问题：**
- Anima 缺乏统一的 Hook 机制，外部无法在关键节点注入逻辑
- 学习行为和系统事件没有标准化记录
- 无法在执行前后自动触发自定义逻辑
- 与 self-improving-agent 的 `.learnings/` 目录不兼容

**用户需求：**
- 能够监听 Anima 的关键执行节点
- 能够自动记录学习行为和系统事件
- 能够与其他技能（如 self-improving-agent）无缝集成

### 1.3 解决方案

**核心方案：**
1. **Hook 系统基础设施** - 提供统一的 Hook 框架，支持 pre_execute / post_execute / on_error 等核心节点
2. **学习日志系统** - 标准化记录学习行为，自动同步到 `.learnings/` 目录

---

## 🏗️ 二、系统架构

### 2.1 整体架构

```
用户执行（write/edit/memory_write）
         │
         ▼
┌────────────────────────────────────┐
│         Hook Manager                │
│  ┌────────────────────────────────┐ │
│  │ Pre-Execute Hooks             │ │
│  │ - auth_check                  │ │
│  │ - context_validation          │ │
│  └────────────────────────────────┘ │
│  ┌────────────────────────────────┐ │
│  │ Post-Execute Hooks            │ │
│  │ - learning_logger             │ │
│  │ - fact_store                  │ │
│  │ - metrics_tracker             │ │
│  └────────────────────────────────┘ │
│  ┌────────────────────────────────┐ │
│  │ On-Error Hooks                │ │
│  │ - error_handler               │ │
│  │ - retry_logic                │ │
│  └────────────────────────────────┘ │
└────────────────────────────────────┘
         │
         ▼
    Anima Core
```

### 2.2 Hook 系统架构

```
┌─────────────────────────────────────────┐
│            Hook Manager                 │
├─────────────────────────────────────────┤
│  1. Hook Registry                       │
│     - registered_hooks: Dict            │
│     - hook_metadata: Dict               │
│     - enabled_hooks: Set               │
│                                         │
│  2. Hook Executor                      │
│     - execute_pre_hooks()              │
│     - execute_post_hooks()             │
│     - execute_error_hooks()            │
│                                         │
│  3. Hook Metadata                      │
│     - name: str                        │
│     - description: str                 │
│     - trigger: HookTrigger             │
│     - priority: int                   │
│     - enabled: bool                    │
│                                         │
└─────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────┐
│         Hook Store (SQLite)             │
├─────────────────────────────────────────┤
│  hooks:                                 │
│  - hook_id                             │
│  - name                                │
│  - description                          │
│  - trigger                              │
│  - priority                            │
│  - enabled                              │
│  - created_at                           │
│  - updated_at                           │
│                                         │
│  hook_executions:                       │
│  - execution_id                         │
│  - hook_id                             │
│  - task_id                              │
│  - status                              │
│  - duration_ms                         │
│  - error                               │
│  - created_at                          │
└─────────────────────────────────────────┘
```

### 2.3 学习日志系统架构

```
┌─────────────────────────────────────────┐
│         Learning Logger                 │
├─────────────────────────────────────────┤
│  1. Learning Categories                 │
│     - CORRECTION (纠正)                │
│     - INSIGHT (洞察)                   │
│     - KNOWLEDGE_GAP (知识缺口)         │
│     - BEST_PRACTICE (最佳实践)         │
│     - ERROR (错误)                     │
│                                         │
│  2. Learning Entry Schema              │
│     - id: str                          │
│     - category: LearningCategory       │
│     - priority: Priority               │
│     - status: Status                   │
│     - area: str                        │
│     - summary: str                     │
│     - details: str                     │
│     - suggested_action: str            │
│     - pattern_key: str                │
│     - recurrence_count: int           │
│     - source: str                     │
│     - related_files: List[str]        │
│     - created_at: datetime            │
│     - updated_at: datetime            │
│                                         │
└─────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────┐
│         .learnings/ Directory          │
├─────────────────────────────────────────┤
│  ~/.anima/learnings/                   │
│  ├── LEARNINGS.md                     │
│  ├── corrections/                      │
│  ├── insights/                         │
│  ├── best_practices/                  │
│  └── errors/                           │
└─────────────────────────────────────────┘
```

---

## 📐 三、详细设计

### 3.1 Hook Manager

```python
# ~/.anima/core/hook_manager.py

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Callable, Any, Optional
from datetime import datetime
from pathlib import Path
import json

class HookTrigger(Enum):
    """Hook 触发时机"""
    PRE_EXECUTE = "pre_execute"      # 执行前
    POST_EXECUTE = "post_execute"     # 执行后
    ON_ERROR = "on_error"             # 错误时
    ON_SUCCESS = "on_success"         # 成功时
    ON_TIMEOUT = "on_timeout"         # 超时时

class Priority(Enum):
    """Hook 优先级"""
    CRITICAL = 0    # 最高优先级，必须执行
    HIGH = 1        # 高优先级
    MEDIUM = 2      # 中优先级
    LOW = 3         # 低优先级

@dataclass
class HookMetadata:
    """Hook 元数据"""
    name: str
    description: str
    trigger: HookTrigger
    priority: Priority = Priority.MEDIUM
    enabled: bool = True
    timeout_ms: int = 5000  # 超时时间
    retry_count: int = 0    # 重试次数
    
@dataclass
class HookExecution:
    """Hook 执行记录"""
    hook_id: str
    task_id: str
    status: str  # "success", "failed", "skipped"
    duration_ms: float
    error: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)

class HookManager:
    """Hook 管理器"""
    
    def __init__(self, config_dir: Optional[Path] = None):
        self.config_dir = Path(config_dir or "~/.anima/config").expanduser()
        self.hooks_dir = Path("~/.anima/hooks").expanduser()
        self.hooks_dir.mkdir(parents=True, exist_ok=True)
        
        self.registered_hooks: Dict[str, HookMetadata] = {}
        self.hook_functions: Dict[str, Callable] = {}
        self.hook_store = HookStore(self.config_dir / "hooks.db")
        
        # 内置 Hooks
        self._register_builtin_hooks()
    
    def _register_builtin_hooks(self):
        """注册内置 Hooks"""
        # Learning Logger Hook
        self.register_hook(
            name="learning_logger",
            description="自动记录学习行为到 .learnings/ 目录",
            trigger=HookTrigger.POST_EXECUTE,
            priority=Priority.HIGH,
            func=self._learning_logger_hook
        )
        
        # Auth Check Hook
        self.register_hook(
            name="auth_check",
            description="执行前权限检查",
            trigger=HookTrigger.PRE_EXECUTE,
            priority=Priority.CRITICAL,
            func=self._auth_check_hook
        )
        
        # Error Handler Hook
        self.register_hook(
            name="error_handler",
            description="错误时自动记录和重试",
            trigger=HookTrigger.ON_ERROR,
            priority=Priority.CRITICAL,
            func=self._error_handler_hook
        )
    
    def register_hook(
        self,
        name: str,
        description: str,
        trigger: HookTrigger,
        priority: Priority = Priority.MEDIUM,
        func: Optional[Callable] = None,
        enabled: bool = True
    ):
        """注册 Hook"""
        metadata = HookMetadata(
            name=name,
            description=description,
            trigger=trigger,
            priority=priority,
            enabled=enabled
        )
        
        self.registered_hooks[name] = metadata
        if func:
            self.hook_functions[name] = func
        
        # 保存到存储
        self.hook_store.save_hook(name, metadata)
    
    def unregister_hook(self, name: str):
        """注销 Hook"""
        if name in self.registered_hooks:
            del self.registered_hooks[name]
        if name in self.hook_functions:
            del self.hook_functions[name]
        self.hook_store.delete_hook(name)
    
    def enable_hook(self, name: str):
        """启用 Hook"""
        if name in self.registered_hooks:
            self.registered_hooks[name].enabled = True
            self.hook_store.update_hook_status(name, True)
    
    def disable_hook(self, name: str):
        """禁用 Hook"""
        if name in self.registered_hooks:
            self.registered_hooks[name].enabled = False
            self.hook_store.update_hook_status(name, False)
    
    async def execute_pre_hooks(self, context: Dict[str, Any]) -> bool:
        """执行所有 PRE_EXECUTE Hooks"""
        return await self._execute_hooks_by_trigger(
            HookTrigger.PRE_EXECUTE,
            context
        )
    
    async def execute_post_hooks(self, context: Dict[str, Any]):
        """执行所有 POST_EXECUTE Hooks"""
        await self._execute_hooks_by_trigger(
            HookTrigger.POST_EXECUTE,
            context
        )
    
    async def execute_error_hooks(self, context: Dict[str, Any], error: Exception):
        """执行所有 ON_ERROR Hooks"""
        context["error"] = error
        await self._execute_hooks_by_trigger(
            HookTrigger.ON_ERROR,
            context
        )
    
    async def _execute_hooks_by_trigger(
        self,
        trigger: HookTrigger,
        context: Dict[str, Any]
    ) -> bool:
        """根据触发类型执行 Hooks"""
        # 获取该触发类型的所有 Hooks
        hooks = [
            (name, metadata)
            for name, metadata in self.registered_hooks.items()
            if metadata.trigger == trigger and metadata.enabled
        ]
        
        # 按优先级排序
        hooks.sort(key=lambda x: x[1].priority.value)
        
        success = True
        for name, metadata in hooks:
            execution = await self._execute_single_hook(name, context)
            
            if execution.status == "failed":
                if metadata.priority == Priority.CRITICAL:
                    success = False
                else:
                    # 非关键 Hook 失败不影响主流程
                    pass
        
        return success
    
    async def _execute_single_hook(
        self,
        name: str,
        context: Dict[str, Any]
    ) -> HookExecution:
        """执行单个 Hook"""
        import time
        
        metadata = self.registered_hooks.get(name)
        func = self.hook_functions.get(name)
        
        if not metadata or not func:
            return HookExecution(
                hook_id=name,
                task_id=context.get("task_id", "unknown"),
                status="skipped",
                duration_ms=0,
                error="Hook or function not found"
            )
        
        start_time = time.time()
        
        try:
            # 执行 Hook 函数
            if asyncio.iscoroutinefunction(func):
                await func(context)
            else:
                func(context)
            
            duration_ms = (time.time() - start_time) * 1000
            
            execution = HookExecution(
                hook_id=name,
                task_id=context.get("task_id", "unknown"),
                status="success",
                duration_ms=duration_ms
            )
        
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            
            execution = HookExecution(
                hook_id=name,
                task_id=context.get("task_id", "unknown"),
                status="failed",
                duration_ms=duration_ms,
                error=str(e)
            )
        
        # 记录执行结果
        self.hook_store.save_execution(execution)
        
        return execution
    
    # ========== 内置 Hook Functions ==========
    
    async def _learning_logger_hook(self, context: Dict[str, Any]):
        """学习日志 Hook"""
        logger = LearningLogger()
        
        # 根据上下文判断学习类型
        if context.get("action") == "correct":
            category = LearningCategory.CORRECTION
        elif context.get("action") == "error":
            category = LearningCategory.ERROR
        elif context.get("action") == "insight":
            category = LearningCategory.INSIGHT
        else:
            category = LearningCategory.BEST_PRACTICE
        
        # 记录学习条目
        entry = LearningEntry(
            id=str(uuid.uuid4()),
            category=category,
            summary=context.get("summary", ""),
            details=context.get("details", ""),
            suggested_action=context.get("suggested_action", ""),
            source="hook",
            related_files=context.get("files", [])
        )
        
        logger.log(entry)
    
    async def _auth_check_hook(self, context: Dict[str, Any]) -> bool:
        """权限检查 Hook"""
        # 检查操作是否有权限
        action = context.get("action")
        
        # 危险操作白名单
        dangerous_actions = ["delete", "rm", "sudo"]
        
        if action in dangerous_actions:
            # 需要确认
            if not context.get("confirmed"):
                raise PermissionError(
                    f"危险操作 '{action}' 需要确认"
                )
        
        return True
    
    async def _error_handler_hook(self, context: Dict[str, Any], error: Exception):
        """错误处理 Hook"""
        # 记录错误
        error_logger = ErrorLogger()
        error_logger.log_error(
            error=error,
            context=context
        )
        
        # 检查是否需要重试
        if self._should_retry(error):
            retry_count = context.get("retry_count", 0)
            if retry_count < 3:
                raise RetryableError(error)
```

### 3.2 Learning Logger

```python
# ~/.anima/core/learning_logger.py

from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import List, Optional
import uuid

class LearningCategory(Enum):
    """学习类别"""
    CORRECTION = "correction"          # 纠正
    INSIGHT = "insight"               # 洞察
    KNOWLEDGE_GAP = "knowledge_gap"   # 知识缺口
    BEST_PRACTICE = "best_practice"   # 最佳实践
    ERROR = "error"                   # 错误

class Priority(Enum):
    """优先级"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class Status(Enum):
    """状态"""
    PENDING = "pending"
    APPLIED = "applied"
    REJECTED = "rejected"
    SUPERSEDED = "superseded"

@dataclass
class LearningEntry:
    """学习条目"""
    id: str
    category: LearningCategory
    priority: Priority = Priority.MEDIUM
    status: Status = Status.PENDING
    area: str = ""
    summary: str = ""
    details: str = ""
    suggested_action: str = ""
    source: str = ""  # "hook", "user", "system"
    pattern_key: Optional[str] = None
    recurrence_count: int = 1
    first_seen: datetime = field(default_factory=datetime.now)
    last_seen: datetime = field(default_factory=datetime.now)
    related_files: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

class LearningLogger:
    """学习日志记录器"""
    
    def __init__(self, base_path: Optional[Path] = None):
        self.base_path = Path(base_path or "~/.anima/learnings").expanduser()
        self.base_path.mkdir(parents=True, exist_ok=True)
        
        self.learnings_file = self.base_path / "LEARNINGS.md"
        self._ensure_learnings_file()
    
    def _ensure_learnings_file(self):
        """确保 LEARNINGS 文件存在"""
        if not self.learnings_file.exists():
            self.learnings_file.write_text(
                "# Learning Log\n\n"
                "> 自动记录的学习条目\n\n"
                "---\n"
            )
    
    def log(self, entry: LearningEntry):
        """记录学习条目"""
        # 生成 Markdown 格式
        md_content = self._format_entry(entry)
        
        # 追加到文件
        with open(self.learnings_file, "a", encoding="utf-8") as f:
            f.write(md_content + "\n---\n")
        
        # 同步到 .learnings/ 目录（兼容 self-improving-agent）
        self._sync_to_learnings_dir(entry)
    
    def _format_entry(self, entry: LearningEntry) -> str:
        """格式化为 Markdown"""
        category_emoji = {
            LearningCategory.CORRECTION: "🔧",
            LearningCategory.INSIGHT: "💡",
            LearningCategory.KNOWLEDGE_GAP: "📚",
            LearningCategory.BEST_PRACTICE: "⭐",
            LearningCategory.ERROR: "❌"
        }
        
        emoji = category_emoji.get(entry.category, "📝")
        
        md = f"""
## [{emoji}] {entry.category.value.upper()} - {entry.summary}

**Logged:** {entry.created_at.isoformat()}
**Priority:** {entry.priority.value}
**Status:** {entry.status.value}
**Area:** {entry.area}
**Source:** {entry.source}

### Summary
{entry.summary}

### Details
{entry.details}

### Suggested Action
{entry.suggested_action}

### Metadata
- ID: {entry.id}
- Pattern-Key: {entry.pattern_key or 'N/A'}
- Recurrence-Count: {entry.recurrence_count}
- First-Seen: {entry.first_seen.isoformat()}
- Last-Seen: {entry.last_seen.isoformat()}
- Related Files: {', '.join(entry.related_files) if entry.related_files else 'None'}
"""
        
        return md
    
    def _sync_to_learnings_dir(self, entry: LearningEntry):
        """同步到 .learnings/ 目录（兼容 self-improving-agent）"""
        # self-improving-agent 使用 ~/.learnings/ 或 ~/.anima/.learnings/
        learnings_dir = Path("~/.anima/.learnings").expanduser()
        learnings_dir.mkdir(parents=True, exist_ok=True)
        
        # 按类别创建子目录
        category_dir = learnings_dir / entry.category.value
        category_dir.mkdir(exist_ok=True)
        
        # 创建文件
        filename = f"{entry.id}_{entry.pattern_key or 'general'}.md"
        filepath = category_dir / filename
        
        # 写入文件
        content = self._format_entry(entry)
        filepath.write_text(content, encoding="utf-8")
```

### 3.3 Hook Store (SQLite)

```python
# ~/.anima/core/hook_store.py

import sqlite3
from pathlib import Path
from typing import Dict, Optional
from datetime import datetime

class HookStore:
    """Hook 数据存储（SQLite）"""
    
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        """初始化数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # hooks 表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS hooks (
                hook_id TEXT PRIMARY KEY,
                name TEXT UNIQUE NOT NULL,
                description TEXT,
                trigger TEXT NOT NULL,
                priority INTEGER DEFAULT 2,
                enabled INTEGER DEFAULT 1,
                timeout_ms INTEGER DEFAULT 5000,
                retry_count INTEGER DEFAULT 0,
                created_at TEXT,
                updated_at TEXT
            )
        """)
        
        # hook_executions 表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS hook_executions (
                execution_id INTEGER PRIMARY KEY AUTOINCREMENT,
                hook_id TEXT NOT NULL,
                task_id TEXT,
                status TEXT NOT NULL,
                duration_ms REAL,
                error TEXT,
                created_at TEXT,
                FOREIGN KEY (hook_id) REFERENCES hooks(hook_id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    def save_hook(self, name: str, metadata: HookMetadata):
        """保存 Hook 元数据"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        now = datetime.now().isoformat()
        
        cursor.execute("""
            INSERT OR REPLACE INTO hooks
            (hook_id, name, description, trigger, priority, enabled, timeout_ms, retry_count, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            name,
            metadata.name,
            metadata.description,
            metadata.trigger.value,
            metadata.priority.value,
            int(metadata.enabled),
            metadata.timeout_ms,
            metadata.retry_count,
            now,
            now
        ))
        
        conn.commit()
        conn.close()
    
    def save_execution(self, execution: HookExecution):
        """保存 Hook 执行记录"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO hook_executions
            (hook_id, task_id, status, duration_ms, error, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            execution.hook_id,
            execution.task_id,
            execution.status,
            execution.duration_ms,
            execution.error,
            execution.created_at.isoformat()
        ))
        
        conn.commit()
        conn.close()
    
    def get_hook_stats(self, hook_id: str) -> Dict:
        """获取 Hook 统计"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END) as success,
                SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed,
                AVG(duration_ms) as avg_duration
            FROM hook_executions
            WHERE hook_id = ?
        """, (hook_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        return {
            "total": row[0] or 0,
            "success": row[1] or 0,
            "failed": row[2] or 0,
            "avg_duration_ms": row[3] or 0
        }
    
    def delete_hook(self, name: str):
        """删除 Hook"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM hooks WHERE name = ?", (name,))
        conn.commit()
        conn.close()
    
    def update_hook_status(self, name: str, enabled: bool):
        """更新 Hook 状态"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        now = datetime.now().isoformat()
        cursor.execute(
            "UPDATE hooks SET enabled = ?, updated_at = ? WHERE name = ?",
            (int(enabled), now, name)
        )
        conn.commit()
        conn.close()
```

---

## 📁 四、文件结构

```
anima-aios/
├── core/
│   ├── __init__.py
│   ├── hook_manager.py      # Hook 管理器 ⭐ 新增
│   ├── hook_store.py        # Hook 数据存储 ⭐ 新增
│   ├── learning_logger.py    # 学习日志记录器 ⭐ 新增
│   └── ... (existing files)
│
├── hooks/                    # Hook 配置目录 ⭐ 新增
│   ├── README.md
│   └── builtin/
│       ├── learning_logger.yaml
│       ├── auth_check.yaml
│       └── error_handler.yaml
│
├── tests/
│   └── test_hook_manager.py  # 测试 ⭐ 新增
│
└── docs/
    └── HOOK_SYSTEM.md        # Hook 系统文档 ⭐ 新增
    └── DESIGN_v6.2.4_HOOK_SYSTEM.md  # 详细设计 ⭐ 新增
```

---

## 🧪 五、测试计划

### 5.1 单元测试

```python
# tests/test_hook_manager.py

import pytest
import asyncio
from pathlib import Path
from anima.core.hook_manager import HookManager, HookTrigger, Priority

class TestHookManager:
    """Hook Manager 测试"""
    
    @pytest.fixture
    def hook_manager(self, tmp_path):
        """创建测试用 HookManager"""
        config_dir = tmp_path / "config"
        return HookManager(config_dir=config_dir)
    
    def test_register_hook(self, hook_manager):
        """测试注册 Hook"""
        hook_manager.register_hook(
            name="test_hook",
            description="Test hook",
            trigger=HookTrigger.PRE_EXECUTE,
            priority=Priority.HIGH
        )
        
        assert "test_hook" in hook_manager.registered_hooks
        metadata = hook_manager.registered_hooks["test_hook"]
        assert metadata.trigger == HookTrigger.PRE_EXECUTE
        assert metadata.priority == Priority.HIGH
    
    def test_enable_disable_hook(self, hook_manager):
        """测试启用/禁用 Hook"""
        hook_manager.register_hook(
            name="test_hook",
            description="Test hook",
            trigger=HookTrigger.POST_EXECUTE
        )
        
        hook_manager.disable_hook("test_hook")
        assert not hook_manager.registered_hooks["test_hook"].enabled
        
        hook_manager.enable_hook("test_hook")
        assert hook_manager.registered_hooks["test_hook"].enabled
    
    @pytest.mark.asyncio
    async def test_execute_pre_hooks(self, hook_manager):
        """测试执行 PRE_EXECUTE Hooks"""
        executed = []
        
        async def test_func(context):
            executed.append(context)
        
        hook_manager.register_hook(
            name="test_hook",
            description="Test hook",
            trigger=HookTrigger.PRE_EXECUTE,
            func=test_func
        )
        
        context = {"task_id": "test_001", "action": "write"}
        result = await hook_manager.execute_pre_hooks(context)
        
        assert result is True
        assert len(executed) == 1
        assert executed[0]["task_id"] == "test_001"
    
    @pytest.mark.asyncio
    async def test_execute_error_hooks(self, hook_manager):
        """测试执行 ON_ERROR Hooks"""
        error_handler_calls = []
        
        async def error_func(context):
            error_handler_calls.append(context)
        
        hook_manager.register_hook(
            name="error_handler",
            description="Error handler",
            trigger=HookTrigger.ON_ERROR,
            func=error_func
        )
        
        context = {"task_id": "test_001"}
        error = ValueError("Test error")
        
        await hook_manager.execute_error_hooks(context, error)
        
        assert len(error_handler_calls) == 1
        assert error_handler_calls[0]["error"] == error
```

---

## 📊 六、验收标准

### 6.1 功能验收

- [ ] Hook Manager 可以注册/注销/启用/禁用 Hooks
- [ ] PRE_EXECUTE / POST_EXECUTE / ON_ERROR Hooks 正确触发
- [ ] Hook 执行顺序按优先级排序
- [ ] Hook 执行结果正确记录到 SQLite
- [ ] Learning Logger 正确记录学习条目到 LEARNINGS.md
- [ ] Learning Logger 正确同步到 .learnings/ 目录（兼容 self-improving-agent）

### 6.2 性能验收

- [ ] 单个 Hook 执行时间 < 50ms
- [ ] Hook Manager 初始化时间 < 100ms
- [ ] 支持至少 10 个并发 Hook

### 6.3 兼容性验收

- [ ] 与现有 v6.2.x 代码完全兼容
- [ ] 与 self-improving-agent 的 .learnings/ 目录完全兼容
- [ ] 不破坏现有 memory_watcher 功能

---

## 🚀 七、开发计划

### 阶段 1：基础框架（1 天）
- [ ] 实现 HookStore (SQLite)
- [ ] 实现 HookManager 基础结构
- [ ] 实现 Hook 注册/注销/启用/禁用
- [ ] 单元测试覆盖

### 阶段 2：执行引擎（1 天）
- [ ] 实现 execute_pre_hooks
- [ ] 实现 execute_post_hooks
- [ ] 实现 execute_error_hooks
- [ ] 实现优先级排序
- [ ] 集成测试覆盖

### 阶段 3：学习日志（1 天）
- [ ] 实现 LearningLogger
- [ ] 实现 LEARNINGS.md 格式
- [ ] 实现 .learnings/ 目录同步
- [ ] 文档编写

### 阶段 4：集成测试（0.5 天）
- [ ] 与 memory_watcher 集成
- [ ] 与 self-improving-agent 兼容测试
- [ ] 性能测试
- [ ] 上线准备

---

## 版本历史

| 版本 | 日期 | 作者 | 变更 |
|------|------|------|------|
| v1.0 | 2026-03-29 | 清禾 | 初始版本 |

---

_架构只能演进，不能退化。—— 立文铁律_
_先诚实，再迭代。代码要配得上宣传。—— 清禾_
