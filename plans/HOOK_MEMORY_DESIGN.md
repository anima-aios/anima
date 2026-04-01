# Anima 记忆 Hook 设计方案

**创建日期：** 2026-03-31  
**版本：** v1.0  
**目标：** 解决"每天醒来丢失记忆"问题

---

## 🎯 核心目标

让 Agent 在每次消息处理时都能感知到昨日的记忆，实现真正的记忆闭环。

---

## 🏗️ 两个 Hook 协作

### Hook 1: message-memory

**触发时机：** `message:preprocessed`（每次消息到达）

**功能：**
1. 实时记录用户消息到 memory/YYYY-MM-DD.md
2. 异步写入，不阻塞消息处理

**数据格式：**
```markdown
# 2026-03-31 对话记录

## 10:30 [用户]
今天的任务安排是什么？

## 10:31 [Agent]
昨天我们完成了 v6.2.4 发布，今天开始测试 v6.3.0...
```

---

### Hook 2: wakeup-summary

**触发时机：** `message:preprocessed`（每次消息到达时检查）

**功能：**
1. 检查今天是否已注入过摘要
2. 如果是今天第一次，注入昨日摘要到上下文
3. 更新注入时间戳

**检查逻辑：**
```typescript
const today = new Date().toISOString().split('T')[0]; // "2026-03-31"
const lastInject = await readFile("~/.anima/last_wakeup_inject.txt");

if (lastInject !== today) {
  // 今天第一次，注入摘要
  const summary = await getYesterdaySummary(agentId);
  event.context.bodyForAgent = summary + "\n\n" + event.context.bodyForAgent;
  await writeFile("~/.anima/last_wakeup_inject.txt", today);
}
```

**注入后的消息格式：**
```
=== 昨日记忆摘要 ===
昨天完成了 v6.2.4 发布，今天开始测试 v6.3.0...
主要任务：测试学习成长系统
未完成：决策追踪系统开发
===================

今天的任务安排是什么？
```

---

## 📁 文件结构

```
~/.anima/
├── last_wakeup_inject.txt    # 记录上次注入日期 "2026-03-30"
├── memory/
│   └── 2026-03-31.md        # 今日对话记录（实时追加）
└── summary/
    └── 2026-03-30-summary.md # 昨日摘要（每日生成）
```

---

## 🔄 完整流程

```
用户发送消息
    ↓
message:preprocessed 触发
    ↓
┌─────────────────────────────────────┐
│ Hook 1: message-memory              │
│  - 追加消息到 memory/YYYY-MM-DD.md │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ Hook 2: wakeup-summary             │
│  - 读取 last_wakeup_inject.txt     │
│  - 【是今天第一次消息？】           │
│      ├── 否 → 跳过                 │
│      └── 是 → 注入昨日摘要         │
│          → 更新 last_wakeup_inject.txt │
└─────────────────────────────────────┘
    ↓
Agent 处理消息（已携带昨日摘要）
```

---

## ⚡ 性能考量

| 操作 | 耗时 | 说明 |
|------|------|------|
| 消息追加写入 | ~2-5ms | 异步，不阻塞 |
| 读取时间戳 | ~1-2ms | 本地文件 |
| 日期比较 | <1ms | 内存操作 |
| 摘要注入 | ~5ms | 只在首次时 |

**对比 AI 处理时间（2-10秒）：占比 < 0.5%，几乎无影响**

---

## 🔒 安全与边界

| 边界情况 | 处理方式 |
|---------|---------|
| last_wakeup_inject.txt 不存在 | 视为从未注入，直接注入 |
| 并发消息 | 用 flock 锁保护写入 |
| 摘要文件不存在 | 跳过注入，不阻塞 |
| 跨 Agent 隔离 | 每个 Agent 有独立的 last_wakeup_inject.txt |

---

## ✅ 验收标准

1. 每天第一条消息时，Agent 自动知道昨天做了什么
2. 对话内容实时记录，不丢失
3. 性能影响 < 5ms/消息
4. 多 Agent 并存时互不干扰

---

_最后更新：2026-03-31_  
_清禾_
