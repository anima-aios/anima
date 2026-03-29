# 学习笔记 - Task Planning Skill

**学习日期：** 2026-03-29 14:26  
**技能来源：** task-planning-skill (智能任务规划系统)  
**版本：** 1.0.0  
**类型：** 高优先级（与 Anima 项目管理相关）

---

## 📊 五步评估分析

### 第一步：理解原设计

**解决问题：**
- 复杂任务难以分解
- 依赖关系管理混乱
- 执行过程无法监控
- 失败后难以重试

**核心机制：**
- **任务自动分解（DAG 生成）** - 有向无环图表示任务依赖
- **依赖关系管理** - 明确前后置依赖
- **执行监控和重试** - 失败自动重试
- **可视化进度跟踪** - 实时进度展示
- **并行任务优化** - 最大化并行执行

**使用场景：**
- 复杂项目管理
- 多步骤工作流
- 自动化流程
- 团队协作

---

### 第二步：对比现状

| | Task Planning Skill | Anima AIOS | 差异 |
|---|-------------------|-----------|------|
| **任务分解** | DAG 自动生成 | ❌ 无 | ⚠️ 可补充 |
| **依赖管理** | 明确前后置依赖 | ❌ 无 | ⚠️ 可补充 |
| **执行监控** | 实时进度跟踪 | ❌ 无 | ⚠️ 可补充 |
| **失败重试** | 自动重试机制 | ❌ 无 | ⚠️ 可补充 |
| **并行优化** | 最大化并行执行 | ❌ 无 | ⚠️ 可补充 |

---

### 第三步：评估增强价值

| 吸收点 | 增强价值 | 成本 | 冲突风险 | 分析 |
|-------|---------|------|---------|------|
| **任务分解（DAG）** | 🟢 高（复杂任务管理） | 中 | 🟢 无 | 补充 Anima 的任务拆解能力 |
| **依赖关系管理** | 🟢 高（避免混乱） | 中 | 🟢 无 | 补充依赖追踪 |
| **执行监控** | 🟢 高（可视化进度） | 中 | 🟢 无 | 补充进度追踪 |
| **失败重试** | 🟢 高（容错能力） | 低 | 🟢 无 | 补充容错机制 |
| **并行优化** | 🟡 中（效率提升） | 高 | 🟢 无 | 补充并行执行 |

---

### 第四步：做出决策

| 吸收点 | 决策 | 原因 |
|-------|------|------|
| 任务分解（DAG） | ✅ 吸收 | 复杂任务管理核心 |
| 依赖关系管理 | ✅ 吸收 | 避免执行混乱 |
| 执行监控 | ✅ 吸收 | 可视化进度 |
| 失败重试 | ✅ 吸收 | 容错能力 |
| 并行优化 | ⚠️ 评估 | 复杂度高，简化实现 |

---

### 第五步：决策原因

#### ✅ 吸收（4 项）+ ⚠️ 评估（1 项）

1. **任务分解（DAG）**
   - 增强：复杂任务管理能力
   - 方式：DAG 有向无环图
   - 位置：`~/.anima/core/task_planner.py`

2. **依赖关系管理**
   - 增强：避免执行混乱
   - 方式：明确前后置依赖
   - 位置：`tasks/dependencies.md`

3. **执行监控**
   - 增强：可视化进度
   - 方式：实时状态追踪
   - 位置：`tasks/progress.md`

4. **失败重试**
   - 增强：容错能力
   - 方式：自动重试机制
   - 位置：`~/.anima/core/task_retry.py`

5. **并行优化**
   - 增强：效率提升
   - 方式：识别可并行任务
   - 位置：`~/.anima/core/parallel_executor.py`
   - **评估**：复杂度高，先实现基础版

---

## 🏗️ 核心架构分析

### 任务分解（DAG 生成）

**有向无环图（DAG）结构：**
```python
task = {
    "name": "开发并发布新技能",
    "steps": [
        {"id": "research", "desc": "市场调研", "depends_on": []},
        {"id": "develop", "desc": "技能开发", "depends_on": ["research"]},
        {"id": "test", "desc": "测试验证", "depends_on": ["develop"]},
        {"id": "publish", "desc": "发布到市场", "depends_on": ["test"]},
    ]
}
```

**可视化：**
```
research → develop → test → publish
```

---

### 依赖关系管理

**依赖类型：**
- **Finish-to-Start (FS)** - A 完成后 B 才能开始（最常用）
- **Start-to-Start (SS)** - A 开始后 B 才能开始
- **Finish-to-Finish (FF)** - A 完成后 B 才能完成
- **Start-to-Finish (SF)** - A 开始后 B 才能完成（罕见）

**Anima 简化版：**
```markdown
# tasks/dependencies.md

## 任务依赖关系

### v6.2.4 开发
- research (市场调研)
  └─ develop (技能开发)
      └─ test (测试验证)
          └─ publish (发布)
```

---

### 执行监控

**状态机：**
```
Pending → Ready → In Progress → Review → Done
                              ↓
                          Failed → Retrying → Done
```

**进度追踪：**
```markdown
# tasks/progress.md

## 当前进度

### v6.2.4 开发
- [x] research (市场调研) - 100%
- [x] develop (技能开发) - 100%
- [ ] test (测试验证) - 0% (Waiting: develop)
- [ ] publish (发布) - 0% (Waiting: test)

**总体进度：** 50% (2/4 完成)
**预计完成：** 2026-04-05
```

---

### 失败重试机制

**重试策略：**
```python
retry_config = {
    "max_retries": 3,
    "backoff_factor": 2,  # 指数退避
    "retry_on": ["timeout", "network_error", "rate_limit"],
    "not_retry_on": ["validation_error", "permission_denied"]
}
```

**重试流程：**
```
失败 → 等待 (2^n 秒) → 重试 → 成功
          ↓
      达到最大重试次数 → 标记为 Failed → 通知人类
```

---

### 并行优化

**识别可并行任务：**
```python
# 任务 A 和 B 没有依赖关系 → 可并行执行
tasks = [
    {"id": "A", "depends_on": []},
    {"id": "B", "depends_on": []},
    {"id": "C", "depends_on": ["A", "B"]},  # 等待 A 和 B
]

# 并行执行：A 和 B 同时执行，完成后执行 C
```

**效果：**
- 串行执行：A(1h) + B(1h) + C(1h) = 3 小时
- 并行执行：max(A,B)(1h) + C(1h) = 2 小时
- **节省：** 33% 时间

---

## 💡 对 Anima 的启发

### 1. 任务分解实现

**当前 Anima：**
- 无任务分解

**增强后：**
```python
# ~/.anima/core/task_planner.py

from dataclasses import dataclass
from typing import List, Dict, Optional
from enum import Enum

class TaskStatus(Enum):
    PENDING = "pending"
    READY = "ready"
    IN_PROGRESS = "in_progress"
    REVIEW = "review"
    DONE = "done"
    FAILED = "failed"
    RETRYING = "retrying"

@dataclass
class TaskStep:
    id: str
    description: str
    depends_on: List[str]
    status: TaskStatus = TaskStatus.PENDING
    progress: int = 0
    error: Optional[str] = None
    retry_count: int = 0

class TaskPlanner:
    def __init__(self):
        self.tasks: Dict[str, TaskStep] = {}
    
    def create_task(self, name: str, steps: List[Dict]) -> str:
        """创建任务"""
        task_id = f"task_{name.lower().replace(' ', '_')}"
        
        for step_data in steps:
            step = TaskStep(
                id=step_data['id'],
                description=step_data['desc'],
                depends_on=step_data.get('depends_on', [])
            )
            self.tasks[f"{task_id}.{step.id}"] = step
        
        return task_id
    
    def get_ready_tasks(self) -> List[TaskStep]:
        """获取可执行任务（依赖已满足）"""
        ready = []
        
        for task in self.tasks.values():
            if task.status != TaskStatus.PENDING:
                continue
            
            # 检查所有依赖是否完成
            deps_completed = all(
                self.tasks.get(dep_id, TaskStep(dep_id, "", [])).status == TaskStatus.DONE
                for dep_id in task.depends_on
            )
            
            if deps_completed:
                ready.append(task)
        
        return ready
    
    def update_progress(self, task_id: str, progress: int, error: Optional[str] = None):
        """更新进度"""
        task = self.tasks.get(task_id)
        
        if not task:
            return
        
        task.progress = progress
        
        if error:
            task.error = error
            task.status = TaskStatus.FAILED
        elif progress >= 100:
            task.status = TaskStatus.DONE
        else:
            task.status = TaskStatus.IN_PROGRESS
    
    def get_overall_progress(self) -> float:
        """获取总体进度"""
        if not self.tasks:
            return 0.0
        
        total_progress = sum(task.progress for task in self.tasks.values())
        return total_progress / len(self.tasks)
```

---

### 2. 依赖关系可视化

**当前 Anima：**
- 无依赖管理

**增强后：**
```markdown
# ~/.anima/tasks/dependencies.md

## 任务依赖关系图

### v6.2.4 Hook 系统
```
research → develop → test → publish
   ↓         ↓         ↓        ↓
  完成      进行中     等待     等待
```

### v6.3.0 Self-Improver
```
learning_signals → self_reflection → evolution_strategy
        ↓                ↓                  ↓
     待开始           待开始            待开始
```

## 依赖规则
1. 前置任务未完成，后置任务不能开始
2. 关键路径任务优先执行
3. 并行任务识别：无依赖关系的任务可并行
```

---

### 3. 执行监控实现

**当前 Anima：**
- 无进度追踪

**增强后：**
```python
# ~/.anima/metrics/task_progress.py

class TaskProgressTracker:
    def __init__(self):
        self.progress_file = Path("~/.anima/tasks/progress.md").expanduser()
    
    def generate_progress_report(self, planner: TaskPlanner) -> str:
        """生成进度报告"""
        report = ["# Task Progress Report\n"]
        report.append(f"**Generated:** {datetime.now().isoformat()}\n")
        
        # 总体进度
        overall = planner.get_overall_progress()
        report.append(f"**Overall Progress:** {overall:.1f}%\n")
        
        # 各任务状态
        report.append("\n## Task Status\n")
        
        for task_id, task in planner.tasks.items():
            status_emoji = {
                TaskStatus.PENDING: "⏳",
                TaskStatus.READY: "✅",
                TaskStatus.IN_PROGRESS: "🔄",
                TaskStatus.REVIEW: "👀",
                TaskStatus.DONE: "✅",
                TaskStatus.FAILED: "❌",
                TaskStatus.RETRYING: "🔁"
            }
            
            emoji = status_emoji.get(task.status, "❓")
            
            report.append(f"- {emoji} **{task.id}**: {task.description}")
            report.append(f"  - Progress: {task.progress}%")
            
            if task.error:
                report.append(f"  - Error: {task.error}")
            
            if task.depends_on:
                deps = ", ".join(task.depends_on)
                report.append(f"  - Depends on: {deps}")
            
            report.append("")
        
        # 下一步行动
        ready_tasks = planner.get_ready_tasks()
        if ready_tasks:
            report.append("\n## Ready to Execute\n")
            for task in ready_tasks:
                report.append(f"- {task.id}: {task.description}")
        
        # 保存报告
        self.progress_file.write_text("\n".join(report))
        
        return "\n".join(report)
```

---

### 4. 失败重试机制

**当前 Anima：**
- 无重试机制

**增强后：**
```python
# ~/.anima/core/task_retry.py

import asyncio
from typing import Callable, Any

class TaskRetry:
    def __init__(self, max_retries: int = 3, backoff_factor: float = 2.0):
        self.max_retries = max_retries
        self.backoff_factor = backoff_factor
    
    async def execute_with_retry(
        self,
        func: Callable,
        *args,
        retry_on: tuple = (TimeoutError, ConnectionError),
        **kwargs
    ) -> Any:
        """带重试的执行"""
        last_exception = None
        
        for attempt in range(self.max_retries + 1):
            try:
                return await func(*args, **kwargs)
            
            except retry_on as e:
                last_exception = e
                
                if attempt < self.max_retries:
                    # 指数退避
                    wait_time = self.backoff_factor ** attempt
                    await asyncio.sleep(wait_time)
                else:
                    # 达到最大重试次数
                    raise MaxRetriesExceeded(
                        f"Failed after {self.max_retries} retries: {last_exception}"
                    )
            
            except Exception as e:
                # 不重试的错误
                raise e
        
        return None

class MaxRetriesExceeded(Exception):
    """超过最大重试次数"""
    pass
```

---

### 5. 并行执行优化

**当前 Anima：**
- 串行执行

**增强后：**
```python
# ~/.anima/core/parallel_executor.py

import asyncio
from typing import List, Dict

class ParallelExecutor:
    def __init__(self, max_concurrent: int = 3):
        self.max_concurrent = max_concurrent
        self.semaphore = asyncio.Semaphore(max_concurrent)
    
    async def execute_parallel(
        self,
        tasks: List[Dict],
        executor: Callable
    ) -> Dict:
        """并行执行任务"""
        
        # 识别可并行任务（无依赖关系）
        parallel_groups = self.group_by_dependency(tasks)
        
        results = {}
        
        for group in parallel_groups:
            # 组内任务可并行执行
            group_results = await self.execute_group(group, executor)
            results.update(group_results)
        
        return results
    
    def group_by_dependency(self, tasks: List[Dict]) -> List[List[Dict]]:
        """按依赖关系分组"""
        # 拓扑排序，识别可并行执行的组
        groups = []
        completed = set()
        remaining = tasks.copy()
        
        while remaining:
            # 找出所有依赖已满足的任务
            ready_group = [
                task for task in remaining
                if all(dep in completed for dep in task.get('depends_on', []))
            ]
            
            if not ready_group:
                raise ValueError("Circular dependency detected!")
            
            groups.append(ready_group)
            
            # 标记为已完成
            for task in ready_group:
                completed.add(task['id'])
                remaining.remove(task)
        
        return groups
    
    async def execute_group(
        self,
        group: List[Dict],
        executor: Callable
    ) -> Dict:
        """执行一组并行任务"""
        async def execute_with_semaphore(task):
            async with self.semaphore:
                return await executor(task)
        
        tasks = [execute_with_semaphore(task) for task in group]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        return {
            task['id']: result
            for task, result in zip(group, results)
        }
```

---

## 📋 吸收行动计划

### 本周完成（P0）

1. **实现基础任务规划器**
   ```python
   # ~/.anima/core/task_planner.py
   - TaskStep 数据类
   - TaskPlanner 类
   - 依赖检查
   - 进度追踪
   ```

2. **创建依赖关系模板**
   ```markdown
   # ~/.anima/tasks/dependencies.md
   - 任务依赖图
   - 依赖规则
   ```

3. **实现进度追踪**
   ```python
   # ~/.anima/metrics/task_progress.py
   - 进度报告生成
   - 状态可视化
   ```

### 本月完成（P1）

4. **实现失败重试机制**
   ```python
   # ~/.anima/core/task_retry.py
   - 指数退避重试
   - 错误分类
   ```

5. **实现并行执行（简化版）**
   ```python
   # ~/.anima/core/parallel_executor.py
   - 依赖分组
   - 并发控制
   ```

---

## ⚠️ 注意事项

### 1. 避免过度复杂
- **先实现基础版** - 任务分解 + 依赖管理 + 进度追踪
- **并行执行可选** - 复杂度高，后期优化
- **保持简单** - DAG 结构清晰即可

### 2. 依赖关系管理
- **避免循环依赖** - 检测并报错
- **明确前后置** - 每个任务清楚依赖谁
- **关键路径优先** - 影响总体进度的任务优先

### 3. 失败处理
- **区分错误类型** - 可重试 vs 不可重试
- **指数退避** - 避免频繁重试
- **最大重试次数** - 避免无限重试

---

## 🔗 相关文件

- 技能源码：`/root/.openclaw/技能仓库/task-planning-skill/`
- SKILL.md：技能说明

---

_记录时间：2026-03-29 14:30_  
_记录人：清禾_  
_下次回顾：2026-04-05（周报复盘）_
