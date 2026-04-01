# Anima AIOS - 版本规划 v3.4（04-02 学习更新）

**创建日期：** 2026-03-29 12:11
**更新日期：** 2026-04-02 01:42
**版本：** v3.4
**更新人：** 清禾

---

## 🎯 产品定位（回归初心）

### Anima 是什么
**Anima AIOS 是为所有 OpenClaw Agent 提供的认知成长引擎**

- **核心使命：** "Help your AI Agent grow from 'restarting every day' to 'evolving every day'"
- **服务对象：** 所有 OpenClaw Agent
- **核心价值：** 5 层记忆架构 + 知识宫殿 + 认知画像 + 自进化

---

## 📊 今晚学习总结（04-02）

### 学习技能

| Skill | 结论 | 原因 |
|-------|------|------|
| clawmage-learning-loop | ✅ 立即吸收 | Decision追踪、Lesson lifecycle |
| keep-learning | ✅ 立即吸收 | 增量学习检测 |
| session-logs | ✅ 立即吸收 | 定时扫描替代实时Hook |
| memory-qdrant | ❌ 不采用 | 需要Qdrant服务，Anima已有向量方案 |
| memory-system | ❌ 不采用 | 与Anima 5层重叠 |
| fluid-memory | ✅ 参考 | 遗忘曲线Anima已有更完整 |
| deer-flow | ❌ 不采用 | 字节跳动框架，定位不同 |
| swarm | ❌ 不采用 | OpenAI已废弃 |
| swarms | ❌ 不采用 | 企业级，太复杂 |
| OpenClaw-bot-review | ⚠️ 观察 | Alert机制可借鉴 |
| MoneyPrinterV2 | ❌ 不相关 | 与AI认知无关 |

### 核心收获

1. **实时Hook替代方案**：定时扫描 session JSONL（不用实时Hook，避免打挂）
2. **Compaction触发机制**：搭OpenClaw原生便车
3. **Clawmage Learning Loop**：Decision追踪 + Lesson lifecycle
4. **工作室云脑设计**：PostgreSQL + pgvector

### 清理/合并

- ✅ 删除 openclaw-memory-qdrant-1.0.15（重复）
- ✅ 删除 agency-agents（空目录）
- ✅ learning-method → qy-learning（独立仓库）

---

## 🚀 版本路线图（v3.4 更新）

```
2026-04-02    2026-04-16    2026-04-30    2026-05-14    2026-05-28    2026-06-11    2026-06-25    2026-06-30
    │             │             │             │             │             │             │             │
    ▼             ▼             ▼             ▼             ▼             ▼             ▼             ▼
 v6.3.x        v6.4.x        v6.5.x        v6.6.x        v6.7.x        v6.8.x        v6.9.x        v7.0.x
【学习成长】    【效率成长】    【知识成长】    【记忆成长】    【协作成长】    【推理成长】    【复盘成长】    【自迭代进化】
 完善+安全     5步压缩/Cron   Decision追踪   增量扫描/衰减   团队协作      复杂度推理    交错复习链    自进化闭环
```

---

## 🚀 v6.3.x - 学习成长（进行中）

### 版本主题
**「学习 + 主动 + 安全记忆」** - 解决实时Hook打挂问题，用定时扫描替代

### 核心变更（04-02）

| 原方案 | 问题 | 新方案 |
|--------|------|--------|
| 实时 message:preprocessed Hook | I/O频繁导致服务器打挂 | 定时扫描 session JSONL |

### 新方案：定时批量扫描

```python
class SessionScanner:
    """定时扫描 session JSONL，提取对话写入记忆"""
    
    def __init__(self, interval_minutes=5):
        self.interval = interval_minutes * 60
    
    def scan_and_sync(self):
        """扫描所有 session，提取对话到记忆"""
        for session_file in get_recent_sessions():
            conversations = self.extract_conversations(session_file)
            self.append_to_memory(session_file.agent_id, conversations)
    
    def extract_conversations(self, session_path):
        """用 jq 思路提取对话（user/assistant消息）"""
        # 读取 session JSONL
        # 按日期过滤
        # 提取消息内容
        # 返回结构化列表
```

### 三重触发机制

| 触发方式 | 时机 | 可靠性 |
|---------|------|--------|
| **定时扫描** | 每5-10分钟 | ✅ 稳定 |
| **compaction 前** | OpenClaw memoryFlush 时 | ⚠️ 依赖触发条件 |
| **session 结束** | /new 或 /reset 时 | ✅ 用户主动 |

### 吸收点

| 序号 | 吸收点 | 来源技能 | 实现内容 |
|------|--------|---------|---------|
| 1 | 学习信号触发 | Self-Improving | ✅ 已有 |
| 2 | 自反思机制 | Self-Improving | ✅ 已有 |
| 3 | 7种进化策略 | Evolver | ✅ 已有 |
| 4 | 技能蒸馏 | Evolver | ✅ 已有 |
| 5 | 复杂度评估 | Adaptive Reasoning | ✅ 已有 |
| 6 | 自动推理激活 | Adaptive Reasoning | ✅ 已有 |
| 7 | 任务队列 | agent-autonomy-kit | ✅ 已有 |
| 8 | 主动Heartbeat | agent-autonomy-kit | ✅ 已有 |
| 9 | **定时扫描替代实时Hook** | session-logs | ⭐ 新增 |
| 10 | **Lesson lifecycle** | clawmage-learning-loop | ⭐ 新增 |
| 11 | **Decision追踪系统** | clawmage-learning-loop | ⭐ 新增 |
| 12 | **增量扫描检测** | keep-learning | ⭐ 新增 |

---

## 🚀 v6.4.x - 效率成长（2周）

### 版本主题
**「效率 + 自动化」** - Token优化、Cron自动化、5步压缩

### 吸收点

| 序号 | 吸收点 | 来源技能 | 实现内容 |
|------|--------|---------|---------|
| 1 | **5步压缩法** | ContextCompressor | Token使用降低40% |
| 2 | **Token预算感知** | Adaptive Reasoning | 智能分配计算资源 |
| 3 | **Cron自动化** | agent-autonomy-kit | 定时任务无需人工触发 |
| 4 | **被动复习触发** | fluid-memory | 根据衰减曲线自动触发复习 |
| 5 | **Compaction搭便车** | OpenClaw | 利用原生memoryFlush |

### 核心文件
```
anima-aios/core/
├── compaction_optimizer.py    # 5步压缩
├── token_budget.py         # Token预算感知
├── cron_automation.py      # Cron自动化
└── passive_review.py       # 被动复习触发
```

---

## 🚀 v6.5.x - 知识成长（2周）

### 版本主题
**「Decision追踪 + 知识生命周期」** - 结构化决策、教训管理

### 吸收点（来自 clawmage-learning-loop）

| 序号 | 吸收点 | 实现内容 |
|------|--------|---------|
| 1 | **DEC-NNN决策追踪** | 按类别追踪决策，准确率可视化 |
| 2 | **Lesson lifecycle** | ACTIVE→VALIDATED→CHALLENGED→ARCHIVED |
| 3 | **Correction晋升规则** | 3次重复→询问用户→晋升为规则 |
| 4 | **决策准确率统计** | 月度生成准确率报告 |

### DEC格式
```markdown
# DEC-NNN: [Short Title]
**Category:** tool-selection | strategy | communication | architecture
**Status:** OPEN | RESOLVED
## What was decided
## Why
## Alternatives considered
## Outcome
## Lesson
```

### 教训状态流转
```
ACTIVE ──→ VALIDATED ──→ CHALLENGED ──→ ARCHIVED
  │            │              │
  │            └── 2+次成功   └── 被新证据反驳
  │
  └── 新教训，默认状态
```

---

## 🚀 v6.6.x - 记忆成长（2周）

### 版本主题
**「记忆增强」** - 增量扫描优化、衰减曲线完善

### 吸收点

| 序号 | 吸收点 | 来源技能 | 实现内容 |
|------|--------|---------|---------|
| 1 | **git增量检测** | keep-learning | 只扫描变化的文件 |
| 2 | **遗忘曲线完善** | fluid-memory | 动态阈值（<0.05过滤） |
| 3 | **主动遗忘接口** | fluid-memory | fluid_forget()主动归档 |
| 4 | **冷记忆自动归档** | fluid-memory | 30天未访问移至archive |

### 记忆分层（简化版）

| 层级 | 存储 | 规则 |
|------|------|------|
| 🔥 HOT | MEMORY.md | 7天内访问，≤50行 |
| 🌡️ WARM | brain/ | 8-30天未访问 |
| ❄️ COLD | brain/archive/ | 30天+未访问 |

---

## 🚀 v6.7.x - 协作成长（2周）

### 版本主题
**「团队协作」** - 多Agent知识共享

### 吸收点

| 序号 | 吸收点 | 来源技能 | 实现内容 |
|------|--------|---------|---------|
| 1 | **团队知识同步** | deer-flow | 跨Agent记忆共享 |
| 2 | **团队排行榜** | Anima已有 | 认知维度排名 |
| 3 | **Alert机制** | OpenClaw-bot-review | 异常告警推送 |

---

## 🚀 v6.8.x - 推理成长（2周）

### 版本主题
**「推理增强」** - 复杂任务拆解、多步推理

### 吸收点

| 序号 | 吸收点 | 来源技能 | 实现内容 |
|------|--------|---------|---------|
| 1 | **DAG任务分解** | task-planning-skill | 复杂任务可视化分解 |
| 2 | **推理链追踪** | Adaptive Reasoning | 中高复杂度自动开启 |
| 3 | **失败重试策略** | task-planning-skill | 自动重试+回退 |

---

## 🚀 v6.9.x - 复盘成长（2周）

### 版本主题
**「交错复习链」** - 长期记忆强化

### 吸收点（来自 clawmage-learning-loop）

| 周期 | 频率 | 读取 | 产出 |
|------|------|------|------|
| 🌙 Nightly | 每日 | 今日日志+收件箱 | 日总结+教训提取 |
| 📊 Monthly | 每月1日 | 全月日志 | 月度总结+准确率 |
| 📅 Quarterly | 1/4/7/10月 | 月度总结 | 季度模式 |
| 🎆 Year-End | 1月1日 | 季度报告 | 年度复盘 |

### Quiet Day Protocol
空闲时自动执行：
- 记忆维护（冷/热分层）
- 教训复习（验证或挑战）
- 交叉引用旧日志

---

## 🚀 v7.0.x - 自迭代进化（2周）

### 版本主题
**「完全自进化」** - 闭环自我改进

### 吸收点

| 序号 | 吸收点 | 来源技能 | 实现内容 |
|------|--------|---------|---------|
| 1 | **自进化闭环** | Evolver | 诊断→建议→应用→验证 |
| 2 | **自动规则生成** | clawmage-learning-loop | 3次重复→晋升规则 |
| 3 | **自我诊断** | Self-Improving | 周期性自检+修复 |
| 4 | **进化验证** | Evolver | A/B测试验证效果 |

---

## 📋 工作室云脑规划（PostgreSQL + pgvector）

### 定位
为20 Agent工作室构建的统一知识存储+向量检索+认知成长平台

### 数据分层

| 层级 | 存储 | 说明 |
|------|------|------|
| 结构化 | PostgreSQL | 画像、EXP、等级 |
| 向量 | pgvector | 记忆、知识嵌入 |
| 文件 | 文件系统 | memory/*.md |

### 核心表

```sql
-- Agent画像
CREATE TABLE agents (
    id UUID PRIMARY KEY,
    agent_name VARCHAR(100),
    creativity DECIMAL(5,2),
    application DECIMAL(5,2),
    exp INTEGER,
    level INTEGER
);

-- 记忆向量
CREATE TABLE memories (
    id UUID PRIMARY KEY,
    agent_id UUID REFERENCES agents(id),
    content TEXT,
    embedding vector(1024)
);

-- 教训
CREATE TABLE lessons (
    id UUID PRIMARY KEY,
    title VARCHAR(200),
    status VARCHAR(20) -- active/validated/challenged/archived
);
```

---

## ⚠️ 待确认事项

1. **v6.3.0 发布状态**：实时Hook已撤回，新方案（定时扫描）需确认实现
2. **工作室云脑**：PostgreSQL + pgvector部署待立文确认
3. **Compaction触发**：是否启用OpenClaw原生memoryFlush

---

_版本规划 v3.4_
_最后更新：2026-04-02 01:42_
