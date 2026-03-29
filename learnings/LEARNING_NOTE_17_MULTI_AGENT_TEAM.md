# 学习笔记 - Multi-Agent Team & Agent Team Orchestration

**学习日期：** 2026-03-29  
**学习人：** 清禾  
**技能来源：** 
1. Multi_Agent_Team (OpenClawMP - hesamsheikh)
2. agent-team-orchestration (ClawHub)

---

## 📊 五步评估分析

### 第一步：理解原设计

**解决问题：**
- 单个 Agent 无法面面俱到（上下文窗口限制）
- 缺乏专业化（通用提示产生通用输出）
- 个人创始人倦怠（需要团队而非工具）
- 知识孤岛（营销洞察不会自动转化为开发优先级）
- 多 Agent 协作无规范（角色重叠、质量漂移、手递手混乱）

**核心机制：**
- **Multi-Agent Team**：专业化 Agent + 共享内存 + 单一控制平面 + 计划任务
- **Agent Team Orchestration**：角色定义 + 任务生命周期 + 手递手协议 + 审查工作流

**使用场景：**
- 个人创始人多角色管理（战略/开发/营销/业务）
- 复杂项目多 Agent 协作
- 需要专业化分工的持续工作流
- 并行研究和批处理任务

---

### 第二步：对比现状

| | Multi-Agent Team | Agent Team Orchestration | Anima AIOS | 差异 |
|---|-----------------|-------------------------|-----------|------|
| **专业化 Agent** | 4 个角色（Milo/Josh/营销/开发） | 4 个角色（Orchestrator/Builder/Reviewer/Ops） | 单一 Agent | ⚠️ 可补充 |
| **共享内存** | GOALS.md + DECISIONS.md + PROJECT_STATUS.md | /shared/ 目录（specs/artifacts/reviews/decisions） | MEMORY.md | 🟡 可增强 |
| **私有上下文** | 每个 Agent 有自己的 notes 目录 | 每个 Agent 有自己的 workspace | working-buffer.md | 🟡 相似 |
| **任务生命周期** | ❌ 无明确 | Inbox→Assigned→In Progress→Review→Done/Failed | ❌ 无 | ⚠️ 可补充 |
| **手递手协议** | ❌ 无明确 | 5 要素格式（完成内容/文件路径/验证方法/已知问题/下一步） | ❌ 无 | ⚠️ 可补充 |
| **审查机制** | ❌ 无明确 | 跨角色审查（Builder 审查 spec，Reviewer 审查 build） | ❌ 无 | ⚠️ 可补充 |
| **计划任务** | 每日定时任务（8AM/9AM/10AM/6PM） | Cron-based Ops（standup/dispatch/health check） | 每日 23:00 复盘 | 🟡 可增强 |

---

### 第三步：评估增强价值

| 吸收点 | 增强价值 | 成本 | 冲突风险 | 分析 |
|-------|---------|------|---------|------|
| **专业化 Agent 架构** | 🟢 高（多角色协作） | 中 | 🟢 无 | 补充 Anima 多 Agent 协作能力 |
| **共享内存结构** | 🟢 高（知识同步） | 低 | 🟢 无 | 增强 MEMORY.md 为共享中心 |
| **任务生命周期** | 🟢 高（状态追踪） | 中 | 🟢 无 | 补充任务管理流程 |
| **手递手协议** | 🟢 高（协作效率） | 低 | 🟢 无 | 补充 Agent 间通信规范 |
| **审查机制** | 🟢 高（质量保证） | 中 | 🟢 无 | 补充质量门控 |
| **计划任务系统** | 🟢 高（主动性） | 中 | 🟢 无 | 增强主动性能力 |
| **并行研究模式** | 🟡 中（效率提升） | 中 | 🟢 无 | 补充并行工作流 |
| **批处理模式** | 🟡 中（规模处理） | 中 | 🟢 无 | 补充批量任务能力 |

---

### 第四步：做出决策

| 吸收点 | 决策 | 原因 |
|-------|------|------|
| 专业化 Agent 架构 | ✅ 吸收 | 多角色协作核心 |
| 共享内存结构 | ✅ 吸收 | 知识同步机制 |
| 任务生命周期 | ✅ 吸收 | 状态追踪 |
| 手递手协议 | ✅ 吸收 | 协作规范 |
| 审查机制 | ✅ 吸收 | 质量保证 |
| 计划任务系统 | ✅ 吸收 | 主动性增强 |
| 并行研究模式 | ✅ 吸收 | 效率提升 |
| 批处理模式 | ✅ 吸收 | 规模处理 |

---

### 第五步：决策原因

#### ✅ 全部吸收（8 项）

1. **专业化 Agent 架构**
   - 增强：多角色协作能力
   - 方式：Orchestrator/Builder/Reviewer/Ops 四角色
   - 位置：`team/agents/`

2. **共享内存结构**
   - 增强：知识同步
   - 方式：GOALS.md + DECISIONS.md + PROJECT_STATUS.md
   - 位置：`team/shared/`

3. **任务生命周期**
   - 增强：状态追踪
   - 方式：Inbox→Assigned→In Progress→Review→Done/Failed
   - 位置：`team/tasks/`

4. **手递手协议**
   - 增强：协作效率
   - 方式：5 要素格式
   - 位置：`team/protocols/handoff.md`

5. **审查机制**
   - 增强：质量保证
   - 方式：跨角色审查
   - 位置：`team/reviews/`

6. **计划任务系统**
   - 增强：主动性
   - 方式：每日定时任务 + Cron Ops
   - 位置：`team/schedule/`

7. **并行研究模式**
   - 增强：效率提升
   - 方式：多 Agent 独立研究→合并
   - 位置：`team/patterns/parallel-research.md`

8. **批处理模式**
   - 增强：规模处理
   - 方式：并行批处理
   - 位置：`team/patterns/batch-processing.md`

---

## 🏗️ 核心架构分析

### Multi-Agent Team 架构

```
个人创始人（身兼数职）
    ↓
组建 AI Agent 专家团队
    ↓
┌─────────────────────────────────────────────┐
│           Telegram 控制界面                  │
│  @milo @josh @marketing @dev @all           │
└─────────────────────────────────────────────┘
              ↓         ↓         ↓         ↓
    ┌─────────┐  ┌──────┐  ┌─────────┐  ┌──────┐
    │  Milo   │  │ Josh │  │Marketing│  │ Dev  │
    │ (战略)  │  │(业务)│  │ (营销)  │  │(开发)│
    └─────────┘  └──────┘  └─────────┘  └──────┘
         ↓           ↓           ↓           ↓
    ┌─────────────────────────────────────────────┐
    │          共享内存（所有 Agent 可读）           │
    │  GOALS.md / DECISIONS.md / PROJECT_STATUS   │
    └─────────────────────────────────────────────┘
    ┌─────────────────────────────────────────────┐
    │        私有上下文（每个 Agent 独立）           │
    │  agents/milo/  agents/josh/  ...            │
    └─────────────────────────────────────────────┘
```

### Agent Team Orchestration 架构

```
Orchestrator（指挥者）
    ↓ 分配任务
┌─────────────────────────────────────────────┐
│  Builder ←→ Reviewer ←→ Ops                │
│  (构建)    (审查)      (运维)               │
└─────────────────────────────────────────────┘
              ↓
    ┌─────────────────────┐
    │   任务生命周期       │
    │ Inbox→Review→Done   │
    └─────────────────────┘
              ↓
    ┌─────────────────────┐
    │   手递手协议         │
    │   5 要素格式          │
    └─────────────────────┘
```

---

### 专业化 Agent 角色定义

#### 最小团队（2 个 Agent）
```
Orchestrator — 路由任务，追踪状态
Builder      — 执行工作
```

#### 标准团队（3-4 个 Agent）
```
Orchestrator — 路由、优先级排序、向利益相关者报告
Builder      — 产出品（代码/文档/配置）
Reviewer     — 验证质量、发现遗漏
Ops          — 计划任务、健康检查、机械性工作
```

#### Multi-Agent Team 示例（4 个 Agent）
```
Milo（战略负责人）
- 战略规划和优先级
- 协调其他 Agent
- 每周目标设定和 OKR 追踪
- 综合所有 Agent 的洞察为可执行决策
- 模型：Claude Opus

Josh（业务与增长）
- 定价策略和竞品分析
- 增长指标和 KPI 追踪
- 收入建模和单位经济
- 客户反馈分析
- 模型：Claude Sonnet（快速、分析型）

Marketing（营销）
- 内容创意和起草
- 竞品社交媒体监控
- Reddit/HN/X 趋势追踪
- SEO 关键词研究
- 模型：Gemini（擅长网络研究和长上下文）

Dev（开发）
- 编码和架构决策
- 代码审查和质量检查
- Bug 调查和修复
- 技术文档
- 模型：Claude Opus / Codex
```

---

### 任务生命周期（6 状态）

```
Inbox → Assigned → In Progress → Review → Done | Failed
```

| 状态 | 含义 | 所有者 |
|------|------|--------|
| **Inbox** | 新任务，未分配 | Orchestrator |
| **Assigned** | 已选择 Agent，未开始 | Orchestrator |
| **In Progress** | Agent 正在工作 | Assigned Agent |
| **Review** | 工作完成，待验证 | Reviewer |
| **Done** | 已验证并发布 | Orchestrator |
| **Failed** | 已放弃（有文档记录） | Orchestrator |

**转换规则：**
- Orchestrator：Inbox→Assigned, Assigned→In Progress, Review→Done, 任意→Failed
- Agent：In Progress→Review（提交成果 + 手递手评论）
- Reviewer：Review→In Progress（返回反馈）或 Review→Done（批准）

---

### 手递手协议（5 要素）

**糟糕的手递手：**
```
"Done, check the files."
```

**优秀的手递手：**
```markdown
[Builder] Handoff: Auth module complete at /shared/artifacts/auth/.
- Added JWT validation middleware
- Tests at /shared/artifacts/auth/tests/
- Run `npm test -- --grep auth` to verify
- Known issue: refresh token rotation not implemented (out of scope per spec)
- Next: Reviewer checks error handling paths
```

**5 要素格式：**
1. **What was done** — 完成内容摘要
2. **Where artifacts are** — 确切文件路径
3. **How to verify** — 测试命令或验收标准
4. **Known issues** — 任何不完整或有风险的内容
5. **What's next** — 接收 Agent 的清晰下一步行动

---

### 审查机制（跨角色）

**原则：** 写 spec 的人不审查 build，build 的人不批准自己的工作

**完整质量循环（Spec→Review→Build→Test）：**
```
1. Orchestrator 创建任务，分配给 Spec Writer
2. Spec Writer 产出 spec 到 /shared/specs/[task]-spec.md
3. Orchestrator 分配 spec 审查给 Builder（可行性检查）
4. Builder 审查："可行" / "因 Y 需要改 X"
5. 如需修改 → 返回 Spec Writer → 重新审查
6. Orchestrator 分配构建给 Builder
7. Builder 产出成果到 /shared/artifacts/[task]/
8. Orchestrator 分配审查给 Reviewer
9. Reviewer 批准或返回反馈
10. 如返回 → Builder 修复 → 重新审查
11. Orchestrator 标记 Done，向利益相关者报告
```

**最小版本（2 个 Agent）：**
```
1. Orchestrator 写简要 spec
2. Builder 实现
3. Orchestrator 审查输出
4. Done 或返回修复
```

---

### 共享内存结构

```
team/
├── GOALS.md           # 当前 OKR 和优先级（所有 Agent 可读）
├── DECISIONS.md       # 关键决策日志（只追加）
├── PROJECT_STATUS.md  # 当前项目状态（所有 Agent 更新）
├── tasks/             # 任务记录
│   ├── inbox/         # 待分配任务
│   ├── active/        # 进行中任务
│   └── archive/       # 已完成任务
├── shared/            # 共享目录（所有 Agent 可读写）
│   ├── specs/         # 需求和规格
│   ├── artifacts/     # 构建输出
│   ├── reviews/       # 审查意见和反馈
│   └── decisions/     # 架构和产品决策
└── agents/            # Agent 私有工作区
    ├── milo/          # Milo 的私有上下文和笔记
    ├── josh/          # Josh 的私有上下文
    ├── marketing/     # 营销 Agent 的研究
    └── dev/           # 开发 Agent 的技术笔记
```

**规则：**
- Agent 自由读/写自己的工作区
- Agent 将成果写入 `/shared/` — 从不写入个人工作区
- Agent 可以读任何共享目录
- Orchestrator 可以读所有工作区进行监督

---

### 计划任务系统

#### Multi-Agent Team 日程
```
每日：
- 8:00 AM: Milo 发布晨间站会（汇总夜间 Agent 活动）
- 9:00 AM: Josh 拉取关键指标
- 10:00 AM: Marketing 基于趋势话题提供 3 个内容创意
- 6:00 PM: Milo 发布日终复盘

持续：
- Dev: 监控 CI/CD 健康，PR 进入时审查
- Marketing: Reddit/X 关键词监控（每 2 小时）
- Josh: 竞品价格检查（每周）

每周：
- 周一：Milo 起草本周优先级（所有 Agent 输入）
- 周五：Josh 编译周度指标报告
```

#### Cron-based Ops
```
每日站队（每天早晨）
Agent: Ops
1. 读取所有开放任务
2. 检查过时任务（24 小时 + 无评论）
3. 检查逾期任务
4. 产出站会摘要：
   - 昨天完成了什么
   - 什么在进行中
   - 什么被阻塞
   - 什么过时了
5. 发布到 Orchestrator 或团队频道

任务调度（每几小时或触发时）
Agent: Orchestrator
1. 检查 inbox 新任务
2. 按 urgency/importance 优先级排序
3. 匹配可用 Agent（检查能力）
4. 分配并启动

健康检查（定期）
Agent: Ops
1. 验证共享目录存在且可写
2. 检查孤立任务（已分配但无 Agent 会话）
3. 检查成果路径冲突
4. 报告异常给 Orchestrator
```

---

### 并行研究模式

```
1. Orchestrator 定义研究问题 + 拆分为多个角度
2. 启动 Agent A: "研究 [角度 1]，将发现写入 /shared/specs/research-[topic]-a.md"
3. 启动 Agent B: "研究 [角度 2]，将发现写入 /shared/specs/research-[topic]-b.md"
4. 等待两者完成
5. Orchestrator（或指定 Agent）合并为 /shared/specs/research-[topic]-final.md
6. 使用合并后的研究影响下一个决策
```

**规则：**
- 定义不重叠的角度以避免重复工作
- 为每个 Agent 设置时间/范围限制 — 研究会自动扩展以填充可用时间
- 合并步骤是强制性的 — 没有综合的原始研究是无用的

---

### 批处理模式

```
1. Orchestrator 从列表创建 N 个任务
2. 并行启动最多 M 个 Agent（M ≤ 并发限制）
3. 每个 Agent 选择一个任务，完成，写入输出
4. Orchestrator 在 Agent 完成时收集结果
5. 如有更多任务剩余，启动下一批
6. 所有任务完成后最终聚合
```

**规模：** 从 2-3 个并行 Agent 开始。更多并不总是更快 — 协调开销会增长。

---

### 升级机制

```
1. Agent 在任务上评论："Blocked: [具体问题]"
2. Agent 继续其他工作（如可能）（不要空闲）
3. Orchestrator 看到阻塞，决定：
   a. 直接解决（回答问题，提供访问）
   b. 重新分配给更有能力的 Agent
   c. 升级给人类利益相关者
   d. 降低优先级/推迟任务
4. Orchestrator 评论决定并解除阻塞或重新分配
```

**升级触发：**
- 缺少访问或凭证
- 需要产品决策的模糊需求
- 技术阻塞超出 Agent 专业知识
- 任务超出估计范围 2 倍+

**反模式：** Agent 默默挣扎 30 分钟而不是 10 分钟后升级。设定期望：尽早升级，带上上下文升级。

---

## 💡 对 Anima 的启发

### 1. 多 Agent 团队架构

**当前 Anima：**
- 单一 Agent

**增强后：**
```python
# ~/.anima/team/agents/

# Orchestrator（清禾）
~/.anima/team/agents/orchestrator/SOUL.md
- 路由任务，追踪状态
- 优先级排序
- 向立文报告

# Builder（待创建）
~/.anima/team/agents/builder/SOUL.md
- 代码实现
- 文档编写
- 配置生成

# Reviewer（待创建）
~/.anima/team/agents/reviewer/SOUL.md
- 代码审查
- 质量检查
- 边缘情况测试

# Ops（待创建）
~/.anima/team/agents/ops/SOUL.md
- 每日站会
- 健康检查
- 计划任务
```

---

### 2. 任务生命周期管理

**当前 Anima：**
- 无状态追踪

**增强后：**
```python
# ~/.anima/team/tasks/task_manager.py

class TaskLifecycle:
    STATES = ['Inbox', 'Assigned', 'In Progress', 'Review', 'Done', 'Failed']
    
    def __init__(self):
        self.tasks_dir = Path("~/.anima/team/tasks/").expanduser()
        self.inbox_dir = self.tasks_dir / "inbox"
        self.active_dir = self.tasks_dir / "active"
        self.archive_dir = self.tasks_dir / "archive"
    
    def create_task(self, description: str) -> str:
        """创建任务"""
        task_id = generate_task_id()
        task_file = self.inbox_dir / f"{task_id}.md"
        
        content = f"""# Task {task_id}

**Description:** {description}
**State:** Inbox
**Created:** {datetime.now().isoformat()}

## Comments
"""
        task_file.write_text(content)
        return task_id
    
    def transition(self, task_id: str, new_state: str, agent: str, comment: str):
        """状态转换"""
        task_file = self.find_task_file(task_id)
        
        # 验证转换
        if not self.valid_transition(task_file, new_state):
            raise ValueError(f"Invalid transition to {new_state}")
        
        # 更新状态
        content = task_file.read_text()
        content = content.replace(f"**State:** {self.get_current_state(task_file)}",
                                   f"**State:** {new_state}")
        
        # 添加评论
        content += f"\n- [{agent}] {comment} ({datetime.now().isoformat()})"
        
        task_file.write_text(content)
        
        # 移动文件到正确目录
        self.move_to_state_dir(task_file, new_state)
```

---

### 3. 手递手协议实现

**当前 Anima：**
- 无手递手规范

**增强后：**
```python
# ~/.anima/team/protocols/handoff.py

class HandoffProtocol:
    """手递手协议（5 要素）"""
    
    def format_handoff(self, task_id: str, agent: str, **kwargs) -> str:
        """格式化手递手消息"""
        return f"""[{agent}] Handoff: {kwargs.get('summary', 'Task complete')}.

**What was done:**
{kwargs.get('what_done', 'N/A')}

**Where artifacts are:**
{kwargs.get('artifact_paths', 'N/A')}

**How to verify:**
{kwargs.get('verification_steps', 'N/A')}

**Known issues:**
{kwargs.get('known_issues', 'None')}

**What's next:**
{kwargs.get('next_steps', 'N/A')}
"""
    
    def parse_handoff(self, handoff_text: str) -> dict:
        """解析手递手消息"""
        # 提取 5 要素
        pass
```

---

### 4. 审查机制实现

**当前 Anima：**
- 无审查流程

**增强后：**
```python
# ~/.anima/team/reviews/reviewer.py

class Reviewer:
    """跨角色审查"""
    
    def review_spec(self, spec_path: Path, reviewer: str = 'builder') -> dict:
        """审查规格（Builder 审查可行性）"""
        spec = spec_path.read_text()
        
        # Builder 视角：可行性检查
        issues = []
        
        # 检查 1: 技术可行性
        if not self.technically_feasible(spec):
            issues.append("Technical feasibility concerns")
        
        # 检查 2: 完整性
        if not self.complete(spec):
            issues.append("Missing requirements")
        
        # 检查 3: 清晰度
        if not self.clear(spec):
            issues.append("Ambiguous specifications")
        
        return {
            'approved': len(issues) == 0,
            'issues': issues,
            'reviewer': reviewer
        }
    
    def review_build(self, artifact_path: Path, spec_path: Path, reviewer: str = 'reviewer') -> dict:
        """审查构建（Reviewer 审查是否符合 spec）"""
        spec = spec_path.read_text()
        artifact = artifact_path.read_text()
        
        # Reviewer 视角：符合性检查
        issues = []
        
        # 检查 1: 符合 spec
        if not self.matches_spec(artifact, spec):
            issues.append("Does not match specification")
        
        # 检查 2: 边缘情况
        if not self.edge_cases_handled(artifact):
            issues.append("Edge cases not handled")
        
        # 检查 3: 质量保证
        if not self.quality_checks(artifact):
            issues.append("Quality issues found")
        
        return {
            'approved': len(issues) == 0,
            'issues': issues,
            'reviewer': reviewer
        }
```

---

### 5. 共享内存增强

**当前 Anima：**
- MEMORY.md 单一文件

**增强后：**
```python
# ~/.anima/team/shared/memory_manager.py

class SharedMemory:
    """共享内存管理"""
    
    def __init__(self):
        self.shared_dir = Path("~/.anima/team/shared/").expanduser()
        self.goals_file = self.shared_dir / "GOALS.md"
        self.decisions_file = self.shared_dir / "DECISIONS.md"
        self.project_status_file = self.shared_dir / "PROJECT_STATUS.md"
        
        # 确保目录存在
        self.shared_dir.mkdir(parents=True, exist_ok=True)
    
    def log_decision(self, title: str, context: str, options: list, decision: str, author: str):
        """记录决策"""
        entry = f"""
# Decision: {title}
**Date:** {datetime.now().strftime('%Y-%m-%d')}
**Author:** {author}
**Status:** Accepted

## Context
{context}

## Options Considered
{self.format_options(options)}

## Decision
{decision}

## Consequences
{self.extract_consequences(decision)}
"""
        with open(self.decisions_file, 'a') as f:
            f.write(entry + "\n---\n")
    
    def update_goals(self, goals: list):
        """更新目标"""
        content = "# Current OKRs and Priorities\n\n"
        for i, goal in enumerate(goals, 1):
            content += f"{i}. {goal}\n"
        self.goals_file.write_text(content)
    
    def update_project_status(self, status: str, details: str, updated_by: str):
        """更新项目状态"""
        content = f"""# Project Status

**Last Updated:** {datetime.now().isoformat()}
**Updated By:** {updated_by}

## Current Status
{status}

## Details
{details}
"""
        self.project_status_file.write_text(content)
```

---

### 6. 计划任务系统实现

**当前 Anima：**
- 每日 23:00 复盘

**增强后：**
```python
# ~/.anima/team/schedule/scheduler.py

class TeamScheduler:
    """团队计划任务"""
    
    def __init__(self):
        self.schedule_file = Path("~/.anima/team/schedule.md").expanduser()
    
    def setup_daily_standup(self):
        """设置每日站会"""
        standup_prompt = """
# Daily Standup

**Time:** 8:00 AM
**Agent:** Ops

1. Read all open tasks
2. Check for stale tasks (no comment in 24h+)
3. Check for overdue tasks
4. Produce standup summary:
   - What completed yesterday
   - What's in progress
   - What's blocked
   - What's stale
5. Post to orchestrator
"""
        self.schedule_file.write_text(standup_prompt)
    
    def setup_task_dispatch(self):
        """设置任务调度"""
        dispatch_prompt = """
# Task Dispatch

**Time:** Every 2 hours
**Agent:** Orchestrator

1. Check inbox for new tasks
2. Prioritize by urgency/importance
3. Match to available agents (check capabilities)
4. Assign and spawn
"""
        # 追加到 schedule.md
    
    def setup_health_check(self):
        """设置健康检查"""
        health_prompt = """
# Health Check

**Time:** Every 4 hours
**Agent:** Ops

1. Verify shared directories exist and are writable
2. Check for orphaned tasks (assigned but no agent session)
3. Check for artifact path conflicts
4. Report anomalies to orchestrator
"""
        # 追加到 schedule.md
```

---

## 📋 吸收行动计划

### 本周完成（P1）

1. **创建团队目录结构**
   ```bash
   mkdir -p ~/.anima/team/{agents,shared,tasks,protocols,reviews,schedule}
   mkdir -p ~/.anima/team/agents/{orchestrator,builder,reviewer,ops}
   mkdir -p ~/.anima/team/shared/{specs,artifacts,reviews,decisions}
   mkdir -p ~/.anima/team/tasks/{inbox,active,archive}
   ```

2. **创建 Orchestrator SOUL.md**
   ```markdown
   # ~/.anima/team/agents/orchestrator/SOUL.md
   - 角色和范围
   - 沟通风格
   - 边界
   - 团队上下文
   ```

3. **实现任务生命周期管理**
   ```python
   # ~/.anima/team/tasks/task_manager.py
   - 6 状态管理
   - 状态转换
   - 评论系统
   ```

4. **实现手递手协议**
   ```python
   # ~/.anima/team/protocols/handoff.py
   - 5 要素格式
   - 解析和验证
   ```

### 本月完成（P2）

5. **实现审查机制**
   ```python
   # ~/.anima/team/reviews/reviewer.py
   - Spec 审查（Builder）
   - Build 审查（Reviewer）
   - 跨角色审查
   ```

6. **实现共享内存**
   ```python
   # ~/.anima/team/shared/memory_manager.py
   - GOALS.md
   - DECISIONS.md
   - PROJECT_STATUS.md
   ```

7. **实现计划任务系统**
   ```python
   # ~/.anima/team/schedule/scheduler.py
   - 每日站会
   - 任务调度
   - 健康检查
   ```

8. **实现并行研究模式**
   ```python
   # ~/.anima/team/patterns/parallel_research.py
   - 研究问题拆分
   - 多 Agent 独立研究
   - 合并机制
   ```

9. **实现批处理模式**
   ```python
   # ~/.anima/team/patterns/batch_processing.py
   - 批量任务创建
   - 并行处理
   - 结果聚合
   ```

---

## ⚠️ 注意事项

### 1. 从最小团队开始
- **建议**：从 2 个 Agent 开始（Orchestrator + Builder）
- **原因**：避免过度复杂，逐步添加角色
- **扩展**：根据发现的瓶颈逐步添加 Reviewer 和 Ops

### 2. 审查不可跳过
- **原则**：每个成果至少一双不是创造者的眼睛
- **风险**：跳过审查 3-5 次后质量会下降
- **执行**：即使"小改动"也要审查

### 3. 手递手要详细
- **糟糕**："Done, check the files."
- **优秀**：5 要素完整格式
- **影响**：好的手递手减少 80% 的来回沟通

### 4. 模型匹配角色
- **Orchestrator/Reviewer**：高端模型（判断力）
- **Builder**：中端模型（执行）
- **Ops**：经济型模型（机械工作）
- **不要**：用昂贵模型做机械工作

### 5. 升级要尽早
- **期望**：10 分钟后升级，不要 30 分钟后
- **方式**：带上上下文升级
- **反模式**：默默挣扎

---

## 🔗 相关文件

- Multi_Agent_Team 技能：`/home/技能仓库/Multi_Agent_Team.zip`
- agent-team-orchestration 技能：`/home/技能仓库/agent-team-orchestration/`
- 核心文档：
  - `team-setup.md` - 角色定义、模型选择、工作区隔离
  - `task-lifecycle.md` - 任务状态、转换、评论规范
  - `communication.md` - 异步/同步通信、成果路径
  - `patterns.md` - 已验证的多 Agent 工作流

---

_记录时间：2026-03-29 11:10_  
_记录人：清禾_  
_下次回顾：2026-04-05（周报复盘）_
