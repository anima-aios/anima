# 学习笔记 - Agent Autonomy Kit

**学习日期：** 2026-03-29 14:23  
**技能来源：** agent-autonomy-kit (GitHub: reflectt/agent-autonomy-kit)  
**版本：** 1.0.0  
**类型：** 高优先级（与 Anima v7.0 自迭代相关）

---

## 📊 五步评估分析

### 第一步：理解原设计

**解决问题：**
- Agent 在人类消息之间空闲，浪费 token
- Heartbeat 只是检查"有什么需要注意的吗？"然后回复 HEARTBEAT_OK
- 工作随着人类停止提示而停止
- 订阅限额（token/小时、token/天）未被充分利用

**核心机制：**
- **任务队列** - 始终有工作准备就绪
- **主动 Heartbeat** - 做工作，不只是检查工作
- **团队协作** - Agent 之间沟通和交接任务
- **持续运行** - 工作直到达到限额，然后休眠

**使用场景：**
- Agent 自主完成研究、写作、代码审查等任务
- 团队协作，Agent 之间交接任务
- 利用夜间时间自动工作
- 充分利用 token 预算

---

### 第二步：对比现状

| | Agent Autonomy Kit | Anima AIOS | 差异 |
|---|-----------------|-----------|------|
| **任务队列** | tasks/QUEUE.md（Ready/In Progress/Blocked/Done） | ❌ 无 | ⚠️ 可补充 |
| **主动 Heartbeat** | 做有意义的工作 | 每日凌晨自动提炼 | 🟡 可增强 |
| **持续运行** | 15-30 分钟 heartbeat，充分利用 token | 按需触发 | ⚠️ 可补充 |
| **团队协作** | Discord 频道沟通 | Vega 消息系统 | 🟡 相似 |
| **Token 预算感知** | 明确预算和优先级 | ❌ 无明确 | ⚠️ 可补充 |

---

### 第三步：评估增强价值

| 吸收点 | 增强价值 | 成本 | 冲突风险 | 分析 |
|-------|---------|------|---------|------|
| **任务队列系统** | 🟢 高（持续工作） | 低 | 🟢 无 | 补充 Anima 的任务管理 |
| **主动 Heartbeat** | 🟢 高（token 利用率） | 中 | 🟢 无 | 增强 Anima 的主动性 |
| **持续运行模式** | 🟡 中（自动化） | 中 | 🟢 无 | 补充 Cron 配置 |
| **Token 预算感知** | 🟢 高（成本优化） | 低 | 🟢 无 | 补充预算管理 |
| **Cron 自动化** | 🟢 高（无人值守） | 低 | 🟢 无 | 补充定时任务 |

---

### 第四步：做出决策

| 吸收点 | 决策 | 原因 |
|-------|------|------|
| 任务队列系统 | ✅ 吸收 | 持续工作核心 |
| 主动 Heartbeat | ✅ 吸收 | token 利用率提升 |
| 持续运行模式 | ✅ 吸收 | 自动化工作 |
| Token 预算感知 | ✅ 吸收 | 成本优化 |
| Cron 自动化 | ✅ 吸收 | 无人值守工作 |

---

### 第五步：决策原因

#### ✅ 全部吸收（5 项）

1. **任务队列系统**
   - 增强：持续工作能力
   - 方式：tasks/QUEUE.md（Ready/In Progress/Blocked/Done）
   - 位置：`~/.anima/tasks/QUEUE.md`

2. **主动 Heartbeat**
   - 增强：token 利用率
   - 方式：从任务队列拉取工作
   - 位置：`~/.anima/HEARTBEAT.md`

3. **持续运行模式**
   - 增强：自动化工作
   - 方式：15-30 分钟 heartbeat 频率
   - 位置：OpenClaw Cron 配置

4. **Token 预算感知**
   - 增强：成本优化
   - 方式：明确预算和优先级
   - 位置：`~/.anima/config/token_budget.md`

5. **Cron 自动化**
   - 增强：无人值守工作
   - 方式：每日报告、晨间启动、夜间工作
   - 位置：OpenClaw Cron

---

## 🏗️ 核心架构分析

### 任务队列（Task Queue）

**位置：** `tasks/QUEUE.md`

**结构：**
```markdown
# Task Queue

## 🔴 Ready (can be picked up)
### High Priority
- [ ] [Task description]

### Medium Priority
- [ ] [Task description]

### Low Priority
- [ ] [Task description]

## 🟡 In Progress
- [ ] @[agent]: [Task description]

## 🔵 Blocked
- [ ] [Task description] (needs: [what's blocking])

## ✅ Done Today
- [x] @[agent]: [Task description]

## 💡 Ideas (not yet tasks)
- [Idea that might become a task]
```

**规则：**
- 任何 Agent 可以领取"Ready"任务
- 开始时标记自己：`@agentname: task`
- 完成后移动到 Done
- 发现新任务时添加

---

### 主动 Heartbeat（Proactive Heartbeat）

**传统被动 Heartbeat：**
```markdown
# Heartbeat
- [ ] 有什么需要注意的吗？
→ HEARTBEAT_OK
```

**主动 Heartbeat：**
```markdown
# Proactive Heartbeat

## 1. Quick Checks (30 seconds)
- [ ] Human messages waiting? → Handle immediately
- [ ] Critical blockers? → Escalate
- [ ] Team needs coordination? → Respond

If nothing urgent, proceed to work mode.

## 2. Work Mode (use your time)
1. Read `tasks/QUEUE.md`
2. Pick highest-priority Ready task you can do
3. Do meaningful work on it
4. Update the queue (move to Done or note progress)
5. If time/tokens remain, pick another task

## 3. Before Finishing
- [ ] Log what you did to `memory/YYYY-MM-DD.md`
- [ ] Update task queue with new tasks discovered
- [ ] Post update to team if significant
```

---

### Token 预算策略

**优先级：**
1. **Human requests** - ALWAYS FIRST
2. **Urgent tasks** - Time-sensitive items
3. **High-impact tasks** - Move needles
4. **Maintenance** - Improvements and cleanup

**预算感知：**
```markdown
## Token Strategy

**Daily budget:** ~X tokens (Claude Max)
**Heartbeat cost:** ~2-5k tokens per run
**Runs available:** ~Y per day

When approaching limits:
- Wrap up current task
- Write detailed handoff notes
- Sleep until reset
```

---

### Cron 自动化配置

**每日进度报告（晚上 10 点）：**
```bash
openclaw cron add \
  --name "Daily Progress Report" \
  --cron "0 22 * * *" \
  --tz "Asia/Shanghai" \
  --session isolated \
  --message "Generate daily progress report. Read tasks/QUEUE.md for completed tasks. Summarize: completed, in progress, blockers, tomorrow's plan."
```

**晨间启动（早上 7 点）：**
```bash
openclaw cron add \
  --name "Morning Kickoff" \
  --cron "0 7 * * *" \
  --tz "Asia/Shanghai" \
  --session main \
  --system-event "Morning kickoff: Review task queue, pick top priorities, spawn team members for parallel work." \
  --wake now
```

**夜间工作（凌晨 3 点）：**
```bash
openclaw cron add \
  --name "Overnight Work" \
  --cron "0 3 * * *" \
  --tz "Asia/Shanghai" \
  --session isolated \
  --message "Overnight work session. Pull tasks from queue that don't need human input. Do research, writing, or analysis. Log progress."
```

---

### 工作流示例

**晨间（6:00 AM）：**
1. Heartbeat 触发
2. Agent 检查：没有紧急人类消息
3. Agent 读取任务队列："Research competitor X pricing"
4. Agent 进行研究，写入发现
5. Agent 更新队列：移动任务到 Done，添加发现的后续任务
6. Agent 在团队频道发布："Competitor research done, see tasks/competitor-analysis.md"

**全天：**
- Heartbeat 每 15-30 分钟触发
- 每次：检查紧急 → 做工作 → 更新队列 → 记录进度
- 人类消息总是优先
- 团队通过频道协调

**夜间（11:00 PM）：**
- 当天最后一次 heartbeat
- Agent 完成当前任务
- 写入详细的交接笔记供明天使用
- 休眠直到早上

---

## 💡 对 Anima 的启发

### 1. 任务队列系统

**当前 Anima：**
- 无任务队列

**增强后：**
```markdown
# ~/.anima/tasks/QUEUE.md

## 🔴 Ready (can be picked up)
### High Priority
- [ ] 实现 v6.2.4 Hook 系统基础设施
- [ ] 创建学习日志系统
- [ ] 整理 multi-agent-collaboration 学习笔记

### Medium Priority
- [ ] 优化 memory_metadata.py 性能
- [ ] 编写单元测试

### Low Priority
- [ ] 清理临时文件
- [ ] 更新文档

## 🟡 In Progress
- [ ] @清禾：学习 agent-autonomy-kit 技能

## 🔵 Blocked
- [ ] 发布 v6.2.4（需要：枢衡 CR 审批）

## ✅ Done Today
- [x] @清禾：完成 agent-autonomy-kit 学习
- [x] @清禾：创建学习笔记

## 💡 Ideas (not yet tasks)
- 实现自动任务发现机制
- 添加任务优先级评分
```

---

### 2. 主动 Heartbeat 实现

**当前 Anima：**
```python
# 被动检查
def heartbeat():
    if urgent_message():
        handle()
    else:
        return "HEARTBEAT_OK"
```

**增强后：**
```python
# ~/.anima/core/proactive_heartbeat.py

class ProactiveHeartbeat:
    def __init__(self):
        self.queue_file = Path("~/.anima/tasks/QUEUE.md").expanduser()
        self.memory_file = Path(f"~/.anima/memory/{datetime.now().strftime('%Y-%m-%d')}.md").expanduser()
    
    def run(self):
        """运行主动 heartbeat"""
        # 1. Quick Checks (30 seconds)
        if self.has_human_messages():
            return self.handle_human_messages()
        
        if self.has_critical_blockers():
            return self.escalate_blockers()
        
        # 2. Work Mode
        task = self.pull_task_from_queue()
        
        if task:
            result = self.do_meaningful_work(task)
            self.update_queue(task, result)
            self.log_progress(result)
            
            # 如果还有时间/token，继续下一个任务
            if self.has_remaining_capacity():
                return self.run()  # 递归继续
        else:
            # 没有任务，创建维护任务
            self.create_maintenance_task()
            return self.run()
        
        # 3. Before Finishing
        self.post_team_update_if_significant()
    
    def pull_task_from_queue(self) -> dict:
        """从队列拉取任务"""
        queue_content = self.queue_file.read_text()
        
        # 解析 Ready 任务
        ready_tasks = self.parse_ready_tasks(queue_content)
        
        if not ready_tasks:
            return None
        
        # 选择最高优先级任务
        return self.select_highest_priority(ready_tasks)
    
    def do_meaningful_work(self, task: dict) -> dict:
        """做有意义的工作"""
        # 根据任务类型执行不同工作
        if task['type'] == 'research':
            return self.do_research(task)
        elif task['type'] == 'writing':
            return self.do_writing(task)
        elif task['type'] == 'code_review':
            return self.do_code_review(task)
        elif task['type'] == 'analysis':
            return self.do_analysis(task)
        else:
            return self.do_generic_work(task)
    
    def has_remaining_capacity(self) -> bool:
        """检查是否还有剩余容量"""
        # 检查 token 使用
        token_used = self.get_token_usage_today()
        token_budget = self.get_token_budget()
        
        # 检查时间
        current_time = datetime.now()
        active_hours_end = time(23, 0)
        
        return token_used < token_budget * 0.8 and current_time.time() < active_hours_end
```

---

### 3. Token 预算追踪

**当前 Anima：**
- 无预算追踪

**增强后：**
```python
# ~/.anima/metrics/token_budget.py

class TokenBudget:
    def __init__(self):
        self.budget_file = Path("~/.anima/config/token_budget.md").expanduser()
        self.usage_file = Path("~/.anima/metrics/token_usage.json").expanduser()
    
    def get_daily_budget(self) -> int:
        """获取每日 token 预算"""
        # 根据订阅类型返回预算
        # Claude Max: ~1,000,000 tokens/day
        # Claude Pro: ~100,000 tokens/day
        return 1000000  # 示例
    
    def get_usage_today(self) -> int:
        """获取今日 token 使用量"""
        if not self.usage_file.exists():
            return 0
        
        usage_data = json.loads(self.usage_file.read_text())
        today = datetime.now().strftime('%Y-%m-%d')
        
        return usage_data.get(today, {}).get('total_tokens', 0)
    
    def get_remaining_budget(self) -> int:
        """获取剩余 token 预算"""
        return self.get_daily_budget() - self.get_usage_today()
    
    def should_sleep(self) -> bool:
        """是否应该休眠"""
        remaining = self.get_remaining_budget()
        heartbeat_cost = 5000  # 估算每次 heartbeat 成本
        
        return remaining < heartbeat_cost * 2  # 保留至少 2 次 heartbeat 的预算
    
    def log_usage(self, tokens_used: int, task_id: str):
        """记录 token 使用"""
        usage_data = self.load_usage_data()
        today = datetime.now().strftime('%Y-%m-%d')
        
        if today not in usage_data:
            usage_data[today] = {
                'total_tokens': 0,
                'tasks': []
            }
        
        usage_data[today]['total_tokens'] += tokens_used
        usage_data[today]['tasks'].append({
            'task_id': task_id,
            'tokens': tokens_used,
            'timestamp': datetime.now().isoformat()
        })
        
        self.save_usage_data(usage_data)
```

---

### 4. Cron 自动化集成

**当前 Anima：**
- 每日 23:00 复盘（已有）

**增强后：**
```python
# ~/.anima/cron/autonomy_crons.py

class AutonomyCrons:
    def setup_all_crons(self):
        """设置所有自动化 Cron"""
        self.setup_daily_progress_report()
        self.setup_morning_kickoff()
        self.setup_overnight_work()
    
    def setup_daily_progress_report(self):
        """每日进度报告（晚上 10 点）"""
        cron_config = {
            'name': 'Daily Progress Report',
            'cron': '0 22 * * *',
            'tz': 'Asia/Shanghai',
            'session': 'isolated',
            'message': '''Generate daily progress report.
            
Read tasks/QUEUE.md for completed tasks.

Summarize:
1. Completed tasks today
2. In progress tasks
3. Blockers needing attention
4. Tomorrow's plan

Output to: ~/.anima/reports/daily_progress_{date}.md'''
        }
        
        self.create_cron(cron_config)
    
    def setup_morning_kickoff(self):
        """晨间启动（早上 7 点）"""
        cron_config = {
            'name': 'Morning Kickoff',
            'cron': '0 7 * * *',
            'tz': 'Asia/Shanghai',
            'session': 'main',
            'system_event': '''Morning kickoff:
1. Review task queue
2. Pick top 3 priorities
3. Spawn team members for parallel work (if needed)
4. Post morning plan to team channel'''
        }
        
        self.create_cron(cron_config)
    
    def setup_overnight_work(self):
        """夜间工作（凌晨 3 点）"""
        cron_config = {
            'name': 'Overnight Work',
            'cron': '0 3 * * *',
            'tz': 'Asia/Shanghai',
            'session': 'isolated',
            'message': '''Overnight work session.

Pull tasks from queue that don't need human input.

Focus on:
- Research tasks
- Writing tasks
- Analysis tasks
- Code review (if clear specs)

Log progress to memory and update task queue.'''
        }
        
        self.create_cron(cron_config)
```

---

### 5. 自主工作指标

**新增指标追踪：**
```python
# ~/.anima/metrics/autonomy_metrics.py

class AutonomyMetrics:
    def __init__(self):
        self.metrics_file = Path("~/.anima/metrics/autonomy_metrics.md").expanduser()
    
    def track_weekly_metrics(self):
        """追踪周度自主指标"""
        metrics = {
            'tasks_completed': self.count_tasks_completed_this_week(),
            'heartbeats_used_productively': self.calculate_productive_heartbeat_percentage(),
            'token_utilization': self.calculate_token_utilization(),
            'human_interventions_needed': self.count_human_interventions()
        }
        
        self.save_metrics(metrics)
        self.generate_insights(metrics)
    
    def calculate_productive_heartbeat_percentage(self) -> float:
        """计算主动 heartbeat 百分比"""
        total_heartbeats = self.count_heartbeats_this_week()
        productive_heartbeats = self.count_heartbeats_that_did_work()
        
        if total_heartbeats == 0:
            return 0.0
        
        return (productive_heartbeats / total_heartbeats) * 100
    
    def calculate_token_utilization(self) -> float:
        """计算 token 利用率"""
        budget = self.get_weekly_budget()
        used = self.get_weekly_usage()
        
        if budget == 0:
            return 0.0
        
        return (used / budget) * 100
    
    def generate_insights(self, metrics: dict):
        """生成洞察"""
        insights = []
        
        if metrics['heartbeats_used_productively'] < 50:
            insights.append("⚠️ Less than 50% heartbeats used productively. Add more tasks to queue.")
        
        if metrics['token_utilization'] < 30:
            insights.append("⚠️ Token utilization low. Consider increasing heartbeat frequency or adding complex tasks.")
        
        if metrics['human_interventions_needed'] > 10:
            insights.append("⚠️ Many human interventions needed. Review task queue for clearer specs.")
        
        self.save_insights(insights)
```

---

## 📋 吸收行动计划

### 本周完成（P0）

1. **创建任务队列系统**
   ```bash
   mkdir -p ~/.anima/tasks
   cat > ~/.anima/tasks/QUEUE.md << 'EOF'
   # Task Queue
   
   ## 🔴 Ready (can be picked up)
   ### High Priority
   - [ ] 实现 v6.2.4 Hook 系统基础设施
   
   ## 🟡 In Progress
   - [ ] @清禾：学习 agent-autonomy-kit
   
   ## 🔵 Blocked
   ## ✅ Done Today
   ## 💡 Ideas
   EOF
   ```

2. **更新 HEARTBEAT.md**
   ```markdown
   # ~/.anima/HEARTBEAT.md
   
   ## 1. Quick Checks (30 seconds)
   - [ ] Human messages waiting?
   - [ ] Critical blockers?
   
   ## 2. Work Mode
   1. Read `tasks/QUEUE.md`
   2. Pick highest-priority Ready task
   3. Do meaningful work
   4. Update queue
   
   ## 3. Before Finishing
   - [ ] Log to memory
   - [ ] Update queue
   ```

3. **设置 Cron 自动化**
   ```bash
   # 每日进度报告
   openclaw cron add --name "Daily Progress Report" --cron "0 22 * * *"
   
   # 晨间启动
   openclaw cron add --name "Morning Kickoff" --cron "0 7 * * *"
   
   # 夜间工作
   openclaw cron add --name "Overnight Work" --cron "0 3 * * *"
   ```

### 本月完成（P1）

4. **实现 Token 预算追踪**
   ```python
   # ~/.anima/metrics/token_budget.py
   - 每日预算配置
   - 使用量追踪
   - 休眠决策
   ```

5. **实现自主工作指标**
   ```python
   # ~/.anima/metrics/autonomy_metrics.py
   - 周度指标追踪
   - 洞察生成
   ```

---

## ⚠️ 注意事项

### 1. 避免反模式
- ❌ **被动 heartbeat** - "HEARTBEAT_OK" 浪费工作机会
- ❌ **无任务队列** - Agent 不知道做什么工作
- ❌ **忽略限额** - 在任务中途被限流会丢失上下文
- ❌ **无交接笔记** - 下次启动从头开始

### 2. Token 预算意识
- 人类请求：总是优先
- 紧急任务：时间敏感项目
- 高影响力任务：推动关键指标
- 维护任务：改进和清理

### 3. 任务队列维护
- 发现新任务时立即添加
- 完成任务后清理 Done 列表（每日）
- 定期回顾 Ideas，转化为任务

---

## 🔗 相关文件

- 技能源码：`/root/.openclaw/技能仓库/agent-autonomy-kit/`
- README.md：完整文档
- templates/QUEUE.md：任务队列模板
- templates/HEARTBEAT.md：主动 heartbeat 模板

---

_记录时间：2026-03-29 14:30_  
_记录人：清禾_  
_下次回顾：2026-04-05（周报复盘）_
