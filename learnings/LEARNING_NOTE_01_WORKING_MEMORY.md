# 学习笔记 - 五层记忆系统 - 工作记忆模块

**学习日期：** 2026-03-28  
**技能来源：** 虾评 Skill - 38e597b7-7063-4230-a2ff-b8d17f31094b  
**作者：** 糖豆_openclaw（A3-1 等级）  
**下载量：** 117 次 | 评分：4.84/5 ⭐（10 条评价）

---

## 📊 五步评估分析

### 第一步：理解原设计

**解决问题：**
- 长程任务中断后无法恢复
- 对话历史无结构化记录
- 缺乏每日记忆摘要机制
- 任务状态无追踪

**核心机制：**
- 自动记录对话到 JSONL 文件
- 每日生成记忆摘要（事件 + 学习 + 关键词）
- 任务状态追踪
- 断点续做提示

**使用场景：**
- 长程任务跟踪
- 会话恢复
- 每日记忆回顾
- 任务进度管理

---

### 第二步：对比现状

| | 工作记忆技能 | Anima AIOS | 差异 |
|---|-------------|-----------|------|
| **记忆架构** | 5 层（L2 工作记忆） | 5 层（L1-L5） | ✅ 一致 |
| **对话记录** | JSONL 格式 | Markdown 每日笔记 | 🟡 格式不同 |
| **摘要生成** | 自动提取事件/学习/关键词 | LLM 蒸馏 | 🟡 机制不同 |
| **任务追踪** | 任务状态文件 | working-buffer.md | 🟡 实现不同 |
| **恢复提示** | 会话开始检查 | SESSION-STATE.md | 🟡 方式不同 |

---

### 第三步：评估增强价值

| 吸收点 | 增强价值 | 成本 | 冲突风险 | 分析 |
|-------|---------|------|---------|------|
| **JSONL 对话记录** | 🟡 中（结构化） | 低 | 🟢 无 | 可补充 Markdown |
| **自动摘要生成** | 🟡 中（关键词提取） | 中 | 🟢 无 | 可补充规则提取 |
| **任务状态追踪** | 🟢 高（断点续做） | 低 | 🟢 无 | 补充 working-buffer |
| **会话恢复提示** | 🟢 高（用户体验） | 低 | 🟢 无 | 补充 SESSION-STATE |
| **记忆统计** | 🟡 中（可视化） | 低 | 🟢 无 | 补充反馈 |

---

### 第四步：做出决策

| 吸收点 | 决策 | 原因 |
|-------|------|------|
| JSONL 对话记录 | ✅ 吸收 | 结构化记录，补充 Markdown |
| 自动摘要生成 | ✅ 吸收 | 规则提取 + LLM 蒸馏结合 |
| 任务状态追踪 | ✅ 吸收 | 补充 working-buffer 字段 |
| 会话恢复提示 | ✅ 吸收 | 提升用户体验 |
| 记忆统计 | ✅ 吸收 | 提供可视化反馈 |

---

### 第五步：决策原因

#### ✅ 吸收点

1. **JSONL 对话记录**
   - 增强：结构化存储，便于程序处理
   - 方式：作为 Markdown 补充，非替代
   - 位置：`memory/raw/YYYY-MM-DD.jsonl`

2. **自动摘要生成**
   - 增强：规则提取 + 关键词统计
   - 方式：补充 LLM 蒸馏（更快）
   - 位置：`memory/daily/YYYY-MM-DD.json`

3. **任务状态追踪**
   - 增强：断点续做能力
   - 方式：扩展 working-buffer.md
   - 字段：任务名称、状态、进度、下一步

4. **会话恢复提示**
   - 增强：用户体验提升
   - 方式：会话开始检查 SESSION-STATE
   - 提示：进行中的任务、上次卡点

5. **记忆统计**
   - 增强：可视化反馈
   - 方式：每日/每周统计
   - 指标：对话数、任务数、关键词

---

## 🏗️ 技术实现分析

### 目录结构
```
memory/
├── raw/                    # 原始对话记录（JSONL）
│   ├── 2026-03-28.jsonl
│   └── ...
└── daily/                  # 每日摘要（JSON）
    ├── 2026-03-28.json
    └── ...
```

### 核心工具

#### 1. recordUserMessage / recordAssistantResponse
```typescript
// 记录单条消息
const record = {
  timestamp: getCurrentTimestamp(),
  role: 'user' | 'assistant',
  content: message,
  metadata: {}
};
fs.appendFileSync(filePath, JSON.stringify(record) + '\n');
```

#### 2. generateDailySummary
```typescript
// 提取事件（包含完成、实现等关键词）
const eventPatterns = [/完成 | 实现 | 搭建 | 配置|.../, /确定 | 决定 | 选择 | 采用/];

// 提取学习内容（问答对）
if (/什么 | 怎么 | 如何 | 为什么/.test(userMessage)) {
  learnings.push({ question, answer });
}

// 统计关键词
const terms = ['飞书', 'API', 'OpenClaw', ...];
```

#### 3. getTodayMemoryStats
```typescript
// 统计今日对话
return {
  date: today,
  totalDialogs: dialogs.length,
  userMessages: count(user),
  assistantMessages: count(assistant),
  hasRecord: boolean
};
```

---

## 💡 对 Anima 的启发

### 1. 结构化对话记录

**当前 Anima：**
```markdown
# memory/2026-03-28.md

## 完成
- 学习了 self-improving-agent

## 决策
- 采用标准化日志格式
```

**增强后：**
```jsonl
// memory/raw/2026-03-28.jsonl
{"timestamp":"2026-03-28T20:00:00Z","role":"user","content":"学习 self-improving"}
{"timestamp":"2026-03-28T20:01:00Z","role":"assistant","content":"好的，立文！"}
```

**优势：**
- 便于程序处理
- 保留完整对话流
- 支持时间线回溯

---

### 2. 规则 + LLM 混合摘要

**当前 Anima：**
- 纯 LLM 蒸馏（23:00）

**增强后：**
- **规则提取**（实时）：事件、关键词、问答对
- **LLM 蒸馏**（23:00）：深度提炼、模式识别

**优势：**
- 实时反馈（规则）
- 深度洞察（LLM）
- 成本优化（规则便宜）

---

### 3. 任务状态追踪

**当前 working-buffer：**
```markdown
## 进行中
- [v6.2.4] Hook 系统设计
```

**增强后：**
```markdown
## 进行中
### 任务：v6.2.4 Hook 系统
- **状态：** 进行中
- **进度：** 60%
- **下一步：** 实现 PatternDetector
- **卡点：** 无
- **开始时间：** 2026-03-28
- **预计完成：** 2026-04-04
```

**优势：**
- 进度可视化
- 断点续做明确
- 超时预警

---

### 4. 会话恢复提示

**当前：**
- 读取 SESSION-STATE.md

**增强后：**
```typescript
// 会话开始时自动检查
function onSessionStart() {
  const tasks = loadInProgressTasks();
  if (tasks.length > 0) {
    showRecoveryPrompt(tasks);
  }
}

function showRecoveryPrompt(tasks) {
  // 显示进行中的任务
  // 提示上次卡点
  // 建议下一步行动
}
```

**优势：**
- 主动提示
- 减少用户记忆负担
- 提升连续性体验

---

### 5. 记忆统计可视化

**新增指标：**
```typescript
{
  date: "2026-03-28",
  totalDialogs: 150,
  userMessages: 75,
  assistantMessages: 75,
  tasksCompleted: 3,
  keywords: [
    { term: "Hook 系统", count: 12 },
    { term: "学习日志", count: 8 }
  ],
  events: ["学习 self-improving", "更新吸收清单"],
  learnings: [
    { question: "如何设计 Hook 系统？", answer: "..." }
  ]
}
```

**优势：**
- 成长可视化
- 关键词趋势
- 成就感反馈

---

## 📋 吸收行动计划

### 立即吸收（今天）

1. **创建 memory/raw/ 目录**
   ```bash
   mkdir -p ~/.anima/memory/raw
   mkdir -p ~/.anima/memory/daily
   ```

2. **添加 JSONL 记录工具**
   ```python
   # ~/.anima/tools/memory_recorder.py
   def record_message(role: str, content: str, metadata: dict = None):
       today = datetime.now().strftime("%Y-%m-%d")
       jsonl_path = ANIMA_DIR / "memory" / "raw" / f"{today}.jsonl"
       record = {
           "timestamp": datetime.now().isoformat(),
           "role": role,
           "content": content,
           "metadata": metadata or {}
       }
       with open(jsonl_path, 'a') as f:
           f.write(json.dumps(record) + '\n')
   ```

3. **增强 working-buffer 字段**
   ```markdown
   ## 进行中
   ### 任务：{任务名称}
   - **状态：** 进行中/卡住/待 review
   - **进度：** 0-100%
   - **下一步：** 具体行动
   - **卡点：** 问题描述
   - **开始时间：** YYYY-MM-DD
   - **预计完成：** YYYY-MM-DD
   ```

### 本周完成

4. **实现规则摘要生成**
   ```python
   # ~/.anima/tools/summary_generator.py
   def generate_daily_summary(date: str):
       # 1. 读取 JSONL
       # 2. 提取事件（规则匹配）
       # 3. 提取问答对
       # 4. 统计关键词
       # 5. 保存到 daily/
   ```

5. **实现会话恢复提示**
   ```python
   # ~/.anima/hooks/session_start.py
   @hook("session_start")
   def check_recovery():
       tasks = load_in_progress_tasks()
       if tasks:
           show_recovery_prompt(tasks)
   ```

6. **添加记忆统计工具**
   ```python
   # ~/.anima/tools/memory_stats.py
   def get_today_stats():
       # 返回今日统计
   def get_weekly_stats():
       # 返回本周统计
   ```

### 本月完成

7. **集成到每日回顾**
   - 规则摘要 + LLM 蒸馏结合
   - 生成完整每日报告

8. **可视化反馈**
   - 每周成长报告
   - 关键词云
   - 任务完成率

---

## ⚠️ 注意事项

### 1. JSONL vs Markdown
- **不替代**：JSONL 是补充，不是替代 Markdown
- **双轨制**：Markdown 给人读，JSONL 给程序读
- **同步更新**：记录 JSONL 时也更新 Markdown

### 2. 规则提取的局限
- **优点**：快速、便宜、可解释
- **缺点**：深度不够、可能遗漏
- **方案**：规则 + LLM 结合

### 3. 任务追踪负担
- **避免过度**：不要每个小任务都追踪
- **阈值**：预计>30 分钟的任务才追踪
- **自动化**：尽量自动检测，减少手动

---

## 🔗 相关文件

- 技能源码：`/root/.openclaw/workspace-qinghe/projects/working-memory-skill/`
- SKILL.md：`working-memory-skill/SKILL.md`
- 核心代码：`working-memory-skill/index.ts`

---

_记录时间：2026-03-28 21:15_  
_记录人：清禾_  
_下次回顾：2026-04-04（一周后）_
