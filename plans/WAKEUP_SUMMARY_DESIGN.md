# Anima AIOS - Wakeup Summary 设计方案

**版本：** v1.0  
**日期：** 2026-04-02  
**状态：** 待开发

---

## 🎯 目标

在每次 session 首次消息时，自动注入昨日记忆摘要，让 Agent 感知"昨天我们做了什么"。

---

## 📐 核心设计

### 触发条件

| 条件 | 说明 |
|------|------|
| **首次消息** | 每个 session 只触发一次 |
| **时间检查** | 必须在凌晨 04:00 之后（避免午夜重复注入） |
| **摘要存在** | 昨日记忆文件必须存在 |

### 触发时机

**方案：OpenClaw Hook - `message:preprocessed`**

但这次用 **flag 控制**，只触发一次：
- 注入前检查 `~/.anima/last_wakeup_inject_{agent_id}.txt`
- 如果当天已注入，跳过
- 注入后更新 flag 文件

---

## 📁 文件结构

```
~/.anima/
├── last_wakeup_inject_qinghe.txt   # 最后注入时间 "2026-04-02"
├── last_wakeup_inject_liuri.txt    # 流萤的最后注入时间
├── memory/
│   ├── 2026-04-01.md              # 昨日记忆
│   └── 2026-04-02.md              # 今日记忆（实时追加）
└── summary/
    └── 2026-04-01-summary.md      # 昨日摘要（由 LLM 生成）
```

---

## 🔄 数据流

```
用户发送第一条消息
    ↓
检查 last_wakeup_inject_{agent_id}.txt
    ↓
【今天已注入？】
  ├─ 是 → 跳过，直接处理消息
  └─ 否 ↓
    ↓
读取 ~/.anima/memory/{yesterday}.md
    ↓
调用 LLM 生成 200-300 字的摘要
    ↓
生成注入文本
    ↓
写入 last_wakeup_inject_{agent_id}.txt
    ↓
Agent 处理消息（携带昨日摘要）
```

---

## 💉 注入格式

```
=== 昨日记忆摘要（2026-04-01）===

**主要完成：**
- 完成了 v6.3.0 学习成长系统发布
- 开发了 Session Memory Sync 定时扫描机制

**重要决策：**
- 工作室云脑采用 PostgreSQL + pgvector 方案
- 实时 Hook 方案撤回，改用定时扫描

**待办/跟进：**
- v6.4.0 效率成长开发
- 工作室云脑部署

===

{用户第一条消息}
```

---

## 🔧 核心代码设计

### 1. WakeupSummary 类

```python
class WakeupSummary:
    """昨日摘要注入器"""
    
    def __init__(self, agent_id: str, facts_base: str = "~/.anima"):
        self.agent_id = agent_id
        self.facts_base = Path(facts_base).expanduser()
        self.inject_flag = self.facts_base / f"last_wakeup_inject_{agent_id}.txt"
        self.memory_dir = self.facts_base / "memory"
        self.summary_dir = self.facts_base / "summary"
    
    def should_inject(self) -> bool:
        """
        检查是否需要注入
        
        条件：
        1. 今天从未注入过
        2. 现在是凌晨 04:00 之后
        3. 昨日记忆文件存在
        """
        # 检查时间（04:00 之前不注入，避免午夜重复）
        hour = datetime.now().hour
        if hour < 4:
            return False
        
        # 检查是否已注入
        if self.inject_flag.exists():
            last_inject = self.inject_flag.read_text().strip()
            today = datetime.now().date().isoformat()
            if last_inject == today:
                return False
        
        # 检查昨日记忆是否存在
        yesterday = (datetime.now() - timedelta(days=1)).date().isoformat()
        memory_file = self.memory_dir / f"{yesterday}.md"
        return memory_file.exists()
    
    def generate_summary(self, memory_content: str) -> str:
        """
        生成摘要（调用 LLM）
        
        使用 gpt-4o-mini 或现有模型
        """
        prompt = f"""请为以下对话记录生成一段 200-300 字的摘要：

{memory_content}

摘要应包含：
1. 主要完成的工作
2. 重要的决策或讨论
3. 待办或跟进事项

请用简洁的语言概括，不需要列表形式。"""
        
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}]
        )
        
        return response.choices[0].message.content
    
    def inject(self) -> str:
        """
        执行注入，返回注入文本
        """
        yesterday = (datetime.now() - timedelta(days=1)).date().isoformat()
        
        # 读取昨日记忆
        memory_file = self.memory_dir / f"{yesterday}.md"
        memory_content = memory_file.read_text()
        
        # 生成摘要
        summary = self.generate_summary(memory_content)
        
        # 更新注入标记
        self.inject_flag.write_text(datetime.now().date().isoformat())
        
        # 返回注入文本
        return f"""=== 昨日记忆摘要（{yesterday}）===

{summary}

"""
```

### 2. OpenClaw Hook 集成

```python
# wakeup_summary_hook.py

from .wakeup_summary import WakeupSummary

def on_message_preprocessed(event):
    """Hook: 每次消息预处理时检查是否需要注入摘要"""
    
    agent_id = event.agent_id
    injector = WakeupSummary(agent_id)
    
    if injector.should_inject():
        summary_text = injector.inject()
        # 注入到消息开头
        event.context.body_for_agent = summary_text + event.context.body_for_agent

# 注册 hook
HOOKS = {
    "message:preprocessed": on_message_preprocessed
}
```

### 3. HEARTBEAT 定时生成摘要

```python
# heartbeat_task.py

def daily_summary_task():
    """每日生成摘要任务"""
    
    # 读取昨日记忆
    yesterday = (datetime.now() - timedelta(days=1)).date().isoformat()
    memory_file = Path("~/.anima/memory").expanduser() / f"{yesterday}.md"
    
    if not memory_file.exists():
        return
    
    # 生成摘要
    injector = WakeupSummary("qinghe")
    summary = injector.generate_summary(memory_file.read_text())
    
    # 保存到 summary 目录
    summary_dir = Path("~/.anima/summary").expanduser()
    summary_dir.mkdir(exist_ok=True)
    
    summary_file = summary_dir / f"{yesterday}-summary.md"
    summary_file.write_text(summary)
    
    print(f"✅ 摘要已生成: {summary_file}")
```

---

## ⏰ 定时任务

### 每日 04:05 执行摘要生成

```bash
# crontab -e
5 4 * * * cd ~/.openclaw/workspace-qinghe/anima-repo-new && python3 -m anima_aios.cron.daily_summary >> /tmp/anima_summary.log 2>&1
```

### 流程

```
04:00 - 开始新的一天
04:05 - 生成昨日摘要（调用 LLM）
04:10 - 等待摘要生成完成
04:10+ - session 首次消息时注入摘要
```

---

## 🔒 安全与边界

| 边界情况 | 处理方式 |
|---------|---------|
| 04:00 之前 | 不注入（避免午夜重复） |
| 昨日记忆不存在 | 跳过注入 |
| 摘要生成失败 | 跳过注入，记录日志 |
| 多 Agent 并发 | 每个 Agent 独立 flag 文件 |
| LLM 调用超时 | 跳过注入，不阻塞消息处理 |

---

## 📊 性能

| 操作 | 耗时 | 说明 |
|------|------|------|
| Flag 检查 | <1ms | 文件存在性检查 |
| 记忆读取 | 5-50ms | 取决于文件大小 |
| LLM 生成摘要 | 2-5s | 首次注入时 |
| 消息处理 | 2-10s | AI 处理时间 |

**首次注入额外耗时：~5 秒（LLM 生成），后续消息无影响**

---

## ✅ 验收标准

1. 每个 session 每天只注入一次昨日摘要
2. 摘要内容准确反映昨日记忆
3. 注入时间在凌晨 04:00 之后
4. 多 Agent 互不干扰
5. LLM 失败时不阻塞消息处理

---

## 🗓️ 开发计划

| 阶段 | 内容 | 优先级 |
|------|------|--------|
| 1 | WakeupSummary 类（flag 控制） | P0 |
| 2 | OpenClaw Hook 集成 | P0 |
| 3 | HEARTBEAT 摘要生成任务 | P1 |
| 4 | Crontab 定时配置 | P1 |
| 5 | 测试验证 | P0 |

---

_最后更新：2026-04-02 03:15_
_清禾_
