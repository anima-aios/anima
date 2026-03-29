# 学习笔记 - Self-Improving + Proactive Agent v1.2.16

**学习日期：** 2026-03-29  
**技能来源：** 技能仓库 - self-improving-1.2.16.zip  
**版本：** 1.2.16  
**类型：** 高优先级（与 Anima 核心能力相关）  
**规模：** 15 个文档文件

---

## 📊 五步评估分析

### 第一步：理解原设计

**解决问题：**
- Agent 无法从错误中学习
- 用户纠正被遗忘
- 知识无法累积和进化
- 缺乏系统化的自我反思机制

**核心机制：**
- **分层记忆系统**：HOT（≤100 行）/ WARM（≤200 行）/ COLD（无限）
- **学习信号触发**：纠正/偏好/模式候选
- **自反思机制**：完成任务后评估改进
- **心跳机制**：定期整理记忆，避免混乱
- **自动晋升/降级**：3 次使用→HOT，30 天未用→WARM，90 天未用→COLD
- **安全边界**：永不存储敏感信息

**使用场景：**
- 用户纠正 Agent 时
- 完成任务后评估结果
- 发现自己知识过时
- 发现更好的方法
- 定期心跳整理

---

### 第二步：对比现状

| | Self-Improving | Anima AIOS | 差异 |
|---|---------------|-----------|------|
| **分层记忆** | HOT/WARM/COLD | 5 层（L1-L5） | 🟡 部分重叠 |
| **学习触发** | 纠正/偏好/模式 | ❌ 无明确 | ⚠️ 可补充 |
| **自反思** | 任务后评估 | ❌ 无 | ⚠️ 可补充 |
| **心跳机制** | 定期整理 | ❌ 无 | ⚠️ 可补充 |
| **晋升/降级** | 自动（3 次/30 天/90 天） | ❌ 无 | ⚠️ 可补充 |
| **安全边界** | 明确禁止存储项 | ❌ 无 | ⚠️ 可补充 |

---

### 第三步：评估增强价值

| 吸收点 | 增强价值 | 成本 | 冲突风险 | 分析 |
|-------|---------|------|---------|------|
| **分层记忆** | 🟡 中（3 层简化版） | 低 | 🟢 无 | 补充 Anima 5 层 |
| **学习触发** | 🟢 高（明确信号） | 低 | 🟢 无 | 补充纠正/偏好检测 |
| **自反思** | 🟢 高（任务后评估） | 低 | 🟢 无 | 补充反思机制 |
| **心跳机制** | 🟢 高（定期整理） | 中 | 🟢 无 | 补充记忆整理 |
| **晋升/降级** | 🟢 高（自动管理） | 中 | 🟢 无 | 补充生命周期 |
| **安全边界** | 🟢 高（隐私保护） | 零 | 🟢 无 | 补充安全规则 |
| **确认流程** | 🟡 中（3 次确认） | 低 | 🟢 无 | 补充用户确认 |

---

### 第四步：做出决策

| 吸收点 | 决策 | 原因 |
|-------|------|------|
| 分层记忆 | ✅ 参考 | 简化版 3 层，补充 Anima 5 层 |
| 学习触发 | ✅ 吸收 | 明确纠正/偏好检测 |
| 自反思 | ✅ 吸收 | 任务后评估机制 |
| 心跳机制 | ✅ 吸收 | 定期记忆整理 |
| 晋升/降级 | ✅ 吸收 | 自动生命周期管理 |
| 安全边界 | ✅ 吸收 | 隐私保护规则 |
| 确认流程 | ✅ 吸收 | 3 次确认规则 |

---

### 第五步：决策原因

#### ✅ 全部吸收（7 项）

1. **学习触发信号**
   - 增强：明确学习时机
   - 方式：纠正/偏好/模式候选检测
   - 位置：learning_signals.py

2. **自反思机制**
   - 增强：任务后评估
   - 方式：3 问题评估（期望/改进/模式）
   - 位置：self_reflection.py

3. **心跳机制**
   - 增强：定期记忆整理
   - 方式：检测变更→保守整理→索引更新
   - 位置：heartbeat.py

4. **晋升/降级规则**
   - 增强：自动生命周期管理
   - 方式：3 次使用→HOT，30 天→WARM，90 天→COLD
   - 位置：memory_lifecycle.py

5. **分层记忆（参考）**
   - 增强：简化 3 层管理
   - 方式：HOT（常加载）/WARM（按需）/COLD（归档）
   - 位置：参考 Anima 5 层架构

6. **安全边界**
   - 增强：隐私保护
   - 方式：永不存储项/谨慎存储项/透明度要求
   - 位置：security_boundaries.py

7. **确认流程**
   - 增强：用户确认
   - 方式：3 次相似纠正→询问确认
   - 位置：confirmation_flow.py

---

## 🏗️ 核心架构分析

### 分层记忆系统

```
~/self-improving/
├── memory.md          # HOT：≤100 行，始终加载
├── index.md           # 主题索引（含行数统计）
├── heartbeat-state.md # 心跳状态
├── corrections.md     # 最后 50 条纠正日志
├── projects/          # WARM：按项目分类
├── domains/           # WARM：按领域分类（code/writing/comms）
└── archive/           # COLD：归档（无限容量）
```

**层级规则：**
| 层级 | 位置 | 容量限制 | 行为 |
|------|------|---------|------|
| **HOT** | memory.md | ≤100 行 | 始终加载 |
| **WARM** | projects/, domains/ | ≤200 行/文件 | 上下文匹配时加载 |
| **COLD** | archive/ | 无限 | 明确查询时加载 |

---

### 学习信号触发

**触发类型：**
| 信号 | 置信度 | 行动 |
|------|--------|------|
| "不，应该做 X" | 高 | 立即记录纠正 |
| "我之前告诉过你..." | 高 | 标记为重复，提升优先级 |
| "总是/从不做 X" | 已确认 | 晋升为偏好 |
| 用户编辑输出 | 中 | 记录为暂定模式 |
| 相同纠正 3 次 | 已确认 | 询问是否设为规则 |
| "对于这个项目..." | 作用域 | 写入项目命名空间 |

**不触发学习：**
- 沉默（不是确认）
- 单一事件
- 假设性讨论
- 第三方偏好（"John 喜欢..."）
- 群聊模式（除非用户确认）
- 隐含偏好（从不推断）

---

### 纠正分类

**按类型：**
| 类型 | 示例 | 命名空间 |
|------|------|---------|
| 格式 | "用项目符号而不是散文" | 全局 |
| 技术 | "SQLite 而不是 Postgres" | 领域/code |
| 沟通 | "消息短一点" | 全局 |
| 项目特定 | "这个仓库用 Tailwind" | projects/{name} |
| 人员特定 | "Marcus 想要 BLUF" | domains/comms |

**按作用域：**
```
Global（全局适用）
  └── Domain（领域适用：code/writing/comms）
       └── Project（项目适用）
            └── Temporary（仅本次会话）
```

---

### 确认流程

**3 次相似纠正后：**
```
Agent: "我注意到您更喜欢 X 而不是 Y（已纠正 3 次）。
        我应该总是这样做吗？
        - 是的，总是
        - 仅在 [上下文] 中
        - 不，视情况而定"

User: "是的，总是"

Agent: → 移动到已确认偏好
       → 从纠正计数器移除
       → 未来使用时引用来源
```

---

### 模式进化阶段

```
1. Tentative（暂定）— 单次纠正，观察重复
    ↓
2. Emerging（新兴）— 2 次纠正，可能模式
    ↓
3. Pending（待定）— 3 次纠正，询问确认
    ↓
4. Confirmed（已确认）— 用户批准，永久除非反转
    ↓
5. Archived（已归档）— 90+ 天未用，保留但不活跃
```

**反转机制：**
```
User: "实际上，我改变主意了，不用 X 了"

Agent: 
1. 归档旧模式（保留历史）
2. 记录反转及时间戳
3. 添加新偏好为暂定
4. "明白了。现在我会做 Y。（之前：X，已归档）"
```

---

### 自反思机制

**触发时机：**
- 完成多步骤任务后
- 收到反馈后（正面或负面）
- 修复 bug 或错误后
- 注意到输出可以更好时

**3 问题评估：**
1. **是否达到期望？** — 比较结果与意图
2. **什么可以更好？** — 识别下次改进点
3. **这是模式吗？** — 如果是，记录到 corrections.md

**日志格式：**
```
CONTEXT: [任务类型]
REFLECTION: [我注意到的]
LESSON: [下次要不同的做法]
```

**示例：**
```
CONTEXT: 构建 Flutter UI
REFLECTION: 间距看起来不对，不得不重做
LESSON: 在展示给用户之前检查视觉间距
```

---

### 心跳机制

**每次心跳开始：**
1. 确保 `~/self-improving/heartbeat-state.md` 存在
2. 立即写入 `last_heartbeat_started_at`（ISO 8601 格式）
3. 读取上次的 `last_reviewed_change_at`
4. 扫描 `~/self-improving/` 中在此时间后变更的文件（排除 heartbeat-state.md 本身）

**如果没有变更：**
- 设置 `last_heartbeat_result: HEARTBEAT_OK`
- 附加简短"无重大变更"说明
- 返回 `HEARTBEAT_OK`

**如果有变更（仅保守整理）：**
- 如果计数或文件引用漂移，刷新 `index.md`
- 通过合并重复或总结冗长条目来压缩超大文件
- 仅在目标明确时将放错位置的文件移动到正确的命名空间
- 精确保留已确认规则和明确纠正
- 审查完成后更新 `last_reviewed_change_at`

**安全规则：**
- 大多数心跳运行应该什么都不做
- 优先追加、总结或索引修复，而不是大规模重写
- 从不删除数据、清空文件或覆盖不确定的文本
- 从不重组 `~/self-improving/` 之外的文件
- 如果作用域模糊，保留文件不动，记录建议的后续操作

---

### 自动晋升/降级规则

**晋升规则：**
- 模式在 7 天内使用 3 次 → 晋升到 HOT
- 用户明确确认 → 晋升到 HOT（永不衰减）

**降级规则：**
- 模式 30 天未用 → 降级到 WARM
- 模式 90 天未用 → 归档到 COLD
- 从不删除（除非用户明确要求）

**压缩规则：**
当文件超出限制时：
1. 将相似的纠正合并为单条规则
2. 归档未使用的模式
3. 总结冗长的条目
4. 从不丢失已确认的偏好

---

### 安全边界

**永不存储：**
| 类别 | 示例 | 原因 |
|------|------|------|
| 凭证 | 密码、API 密钥、令牌、SSH 密钥 | 安全风险 |
| 财务 | 卡号、银行账户、加密货币种子 | 欺诈风险 |
| 医疗 | 诊断、药物、病情 | 隐私、HIPAA |
| 生物识别 | 声音模式、行为指纹 | 身份盗窃 |
| 第三方 | 关于他人的信息 | 未获得同意 |
| 位置模式 | 家庭/工作地址、日常路线 | 人身安全 |
| 访问模式 | 用户可访问的系统 | 权限提升 |

**谨慎存储：**
| 类别 | 规则 |
|------|------|
| 工作上下文 | 项目结束后衰减，永不跨项目分享 |
| 情绪状态 | 仅用户明确分享时，从不推断 |
| 关系 | 仅角色（"经理"、"客户"），无个人详情 |
| 日程 | 一般模式可（"早上忙"），非具体时间 |

**透明度要求：**
1. **按需审计** — 用户问"你知道关于我的什么？"→ 完整导出
2. **来源追踪** — 每条目标记学习时间和方式
3. **解释行动** — "我做 X 是因为你在 [日期] 说过 Y"
4. **无隐藏状态** — 如果影响行为，必须可见
5. **删除验证** — 确认项目已删除，显示更新状态

---

## 💡 对 Anima 的启发

### 1. 学习信号检测器

**当前 Anima：**
- 无明确学习触发

**增强后：**
```python
# ~/.anima/core/learning_signals.py

from enum import Enum
from dataclasses import dataclass
from typing import List, Optional
import re

class SignalType(Enum):
    CORRECTION = "correction"
    PREFERENCE = "preference"
    PATTERN_CANDIDATE = "pattern_candidate"
    SELF_REFLECTION = "self_reflection"

class ConfidenceLevel(Enum):
    HIGH = "high"
    MEDIUM = "medium"
    CONFIRMED = "confirmed"
    TENTATIVE = "tentative"

@dataclass
class LearningSignal:
    type: SignalType
    confidence: ConfidenceLevel
    content: str
    context: str
    timestamp: str
    count: int = 1  # 重复次数

class LearningSignalDetector:
    """学习信号检测器"""
    
    # 纠正信号模式
    CORRECTION_PATTERNS = [
        r'不 (是 | 对).*应该.*',  # "不对，应该..."
        r'实际上.*',  # "实际上..."
        r'你错.*',  # "你错了..."
        r'我更喜欢.*而不是.*',  # "我更喜欢 X 而不是 Y"
        r'记住.*总是.*',  # "记住我总是..."
        r'我之前告诉过你.*',  # "我之前告诉过你..."
        r'停止.*',  # "停止做 X"
        r'你为什么一直.*',  # "你为什么一直..."
    ]
    
    # 偏好信号模式
    PREFERENCE_PATTERNS = [
        r'我喜欢.*',  # "我喜欢当你..."
        r'总是.*为我.*',  # "总是为我做 X"
        r'从不.*',  # "从不做 Y"
        r'我的风格是.*',  # "我的风格是..."
        r'对于.*使用.*',  # "对于 [项目]，使用..."
    ]
    
    def detect(self, user_message: str, context: dict) -> Optional[LearningSignal]:
        """检测学习信号"""
        # 1. 检测纠正信号
        for pattern in self.CORRECTION_PATTERNS:
            if re.search(pattern, user_message, re.IGNORECASE):
                return LearningSignal(
                    type=SignalType.CORRECTION,
                    confidence=ConfidenceLevel.HIGH,
                    content=user_message,
                    context=context.get('task', 'unknown'),
                    timestamp=datetime.now().isoformat()
                )
        
        # 2. 检测偏好信号
        for pattern in self.PREFERENCE_PATTERNS:
            if re.search(pattern, user_message, re.IGNORECASE):
                return LearningSignal(
                    type=SignalType.PREFERENCE,
                    confidence=ConfidenceLevel.CONFIRMED,
                    content=user_message,
                    context=context.get('project', 'global'),
                    timestamp=datetime.now().isoformat()
                )
        
        # 3. 检测模式候选（需要计数）
        # 这需要历史数据，在 LearningManager 中处理
        
        return None
    
    def should_not_learn(self, user_message: str) -> bool:
        """检查是否不应该学习"""
        # 不学习的情况
        ignore_patterns = [
            r'现在.*',  # 一次性指令
            r'在这个文件.*',  # 上下文特定
            r'如果.*会怎样.*',  # 假设性
            r'John.*喜欢.*',  # 第三方偏好
        ]
        
        for pattern in ignore_patterns:
            if re.search(pattern, user_message, re.IGNORECASE):
                return True
        
        return False
```

---

### 2. 自反思机制

**当前 Anima：**
- 无任务后评估

**增强后：**
```python
# ~/.anima/core/self_reflection.py

from dataclasses import dataclass
from typing import Optional
from pathlib import Path

@dataclass
class Reflection:
    context: str  # 任务类型
    reflection: str  # 我注意到的
    lesson: str  # 下次要不同的做法
    timestamp: str
    applied_count: int = 0  # 应用次数

class SelfReflectionManager:
    """自反思管理器"""
    
    def __init__(self):
        self.reflections_dir = Path("~/.anima/reflections/").expanduser()
        self.reflections_dir.mkdir(parents=True, exist_ok=True)
        self.reflections_file = self.reflections_dir / "reflections.md"
    
    def should_reflect(self, task_result: dict) -> bool:
        """判断是否应该反思"""
        # 触发反思的条件
        triggers = [
            task_result.get('is_multi_step', False),  # 多步骤任务
            task_result.get('has_feedback', False),  # 收到反馈
            task_result.get('had_bug', False),  # 修复了 bug
            task_result.get('could_be_better', False),  # 可以更好
        ]
        
        return any(triggers)
    
    def reflect(self, task_result: dict) -> Reflection:
        """执行反思"""
        # 3 问题评估
        met_expectations = self.evaluate_expectations(task_result)
        improvements = self.identify_improvements(task_result)
        is_pattern = self.check_if_pattern(improvements)
        
        reflection = Reflection(
            context=task_result.get('task_type', 'unknown'),
            reflection=f"期望达成：{met_expectations}\n改进点：{improvements}",
            lesson=improvements if is_pattern else "",
            timestamp=datetime.now().isoformat()
        )
        
        # 记录反思
        self.log_reflection(reflection)
        
        return reflection
    
    def evaluate_expectations(self, task_result: dict) -> str:
        """评估是否达到期望"""
        intent = task_result.get('intent', '')
        outcome = task_result.get('outcome', '')
        
        # 比较结果与意图
        if intent == outcome:
            return "完全达到期望"
        elif self.similar(intent, outcome):
            return "基本达到期望"
        else:
            return "未达到期望"
    
    def identify_improvements(self, task_result: dict) -> str:
        """识别改进点"""
        # 分析任务结果，提取改进建议
        improvements = []
        
        if task_result.get('had_error'):
            improvements.append(f"避免错误：{task_result.get('error_message')}")
        
        if task_result.get('took_too_long'):
            improvements.append(f"优化速度：当前耗时{task_result.get('duration')}")
        
        if task_result.get('user_feedback'):
            improvements.append(f"用户反馈：{task_result.get('user_feedback')}")
        
        return "\n".join(improvements) if improvements else "无明显改进点"
    
    def check_if_pattern(self, improvements: str) -> bool:
        """检查是否是模式"""
        # 如果改进点可以应用到未来任务，则是模式
        pattern_keywords = ['总是', '从不', '每次', '应该', '必须']
        return any(kw in improvements for kw in pattern_keywords)
    
    def log_reflection(self, reflection: Reflection):
        """记录反思"""
        with open(self.reflections_file, 'a', encoding='utf-8') as f:
            f.write(f"\n## {reflection.timestamp}\n")
            f.write(f"**CONTEXT:** {reflection.context}\n")
            f.write(f"**REFLECTION:** {reflection.reflection}\n")
            f.write(f"**LESSON:** {reflection.lesson}\n")
```

---

### 3. 心跳机制

**当前 Anima：**
- 无定期记忆整理

**增强后：**
```python
# ~/.anima/core/heartbeat.py

import asyncio
from pathlib import Path
from datetime import datetime, timedelta

class HeartbeatManager:
    """心跳管理器"""
    
    HEARTBEAT_INTERVAL_HOURS = 4  # 每 4 小时
    COOLDOWN_MINUTES = 30  # 30 分钟冷却
    
    def __init__(self):
        self.state_file = Path("~/.anima/heartbeat-state.md").expanduser()
        self.memory_dir = Path("~/.anima/").expanduser()
        self.ensure_state_file()
    
    def ensure_state_file(self):
        """确保状态文件存在"""
        if not self.state_file.exists():
            self.state_file.write_text("""# Heartbeat State

last_heartbeat_started_at: never
last_reviewed_change_at: never
last_heartbeat_result: never
last_actions: none
""")
    
    async def run_heartbeat(self):
        """运行心跳"""
        # 1. 写入开始时间
        self.write_start_time()
        
        # 2. 读取上次审查时间
        last_reviewed = self.read_last_reviewed_change_at()
        
        # 3. 扫描变更文件
        changed_files = self.scan_changed_files(last_reviewed)
        
        if not changed_files:
            # 没有变更
            self.write_result("HEARTBEAT_OK")
            return {"status": "ok", "actions": []}
        
        # 有变更，保守整理
        actions = []
        
        # 4. 刷新索引
        if self.index_needs_refresh():
            self.refresh_index()
            actions.append("refreshed_index")
        
        # 5. 压缩超大文件
        oversized = self.find_oversized_files()
        for file in oversized:
            self.compact_file(file)
            actions.append(f"compacted_{file.name}")
        
        # 6. 移动放错位置的文件（仅目标明确时）
        misplaced = self.find_misplaced_files()
        for file in misplaced:
            target = self.get_clear_target(file)
            if target:
                self.move_file(file, target)
                actions.append(f"moved_{file.name}_to_{target.name}")
        
        # 7. 更新审查时间
        self.write_last_reviewed_change_at()
        self.write_result("HEARTBEAT_OK", actions)
        
        return {"status": "ok", "actions": actions}
    
    def scan_changed_files(self, since: datetime) -> list:
        """扫描变更文件"""
        changed = []
        
        for file in self.memory_dir.glob("**/*.md"):
            if file.name == "heartbeat-state.md":
                continue  # 排除状态文件本身
            
            mtime = datetime.fromtimestamp(file.stat().st_mtime)
            if mtime > since:
                changed.append(file)
        
        return changed
    
    def index_needs_refresh(self) -> bool:
        """索引是否需要刷新"""
        index_file = self.memory_dir / "index.md"
        if not index_file.exists():
            return True
        
        # 检查文件计数是否匹配
        current_count = self.count_memory_files()
        indexed_count = self.read_indexed_count()
        
        return current_count != indexed_count
    
    def find_oversized_files(self, limit_lines: int = 200) -> list:
        """查找超大文件"""
        oversized = []
        
        for file in self.memory_dir.glob("**/*.md"):
            if file.name in ["heartbeat-state.md", "index.md"]:
                continue
            
            line_count = self.count_lines(file)
            if line_count > limit_lines:
                oversized.append(file)
        
        return oversized
    
    def compact_file(self, file: Path):
        """压缩文件"""
        content = file.read_text(encoding='utf-8')
        
        # 合并相似的纠正
        # 总结冗长的条目
        # 归档未使用的模式
        
        # 简化实现：仅删除重复行
        lines = content.split('\n')
        unique_lines = []
        seen = set()
        
        for line in lines:
            if line not in seen:
                unique_lines.append(line)
                seen.add(line)
        
        file.write_text('\n'.join(unique_lines), encoding='utf-8')
    
    def find_misplaced_files(self) -> list:
        """查找放错位置的文件"""
        misplaced = []
        
        # 检查项目文件是否在 projects/ 目录
        # 检查领域文件是否在 domains/ 目录
        # 仅当目标明确时标记
        
        return misplaced
    
    def get_clear_target(self, file: Path) -> Optional[Path]:
        """获取明确的目标路径"""
        # 根据文件名/内容判断目标
        # 仅当目标 100% 明确时返回
        
        return None
```

---

### 4. 记忆生命周期管理

**当前 Anima：**
- 无自动晋升/降级

**增强后：**
```python
# ~/.anima/core/memory_lifecycle.py

from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict

class MemoryLifecycleManager:
    """记忆生命周期管理器"""
    
    PROMOTION_THRESHOLD = 3  # 3 次使用晋升
    PROMOTION_WINDOW_DAYS = 7  # 7 天内
    DEMOTION_WARNING_DAYS = 30  # 30 天未用降级
    ARCHIVE_DAYS = 90  # 90 天未用归档
    
    def __init__(self):
        self.hot_file = Path("~/.anima/memory.md").expanduser()
        self.warm_dir = Path("~/.anima/warm/").expanduser()
        self.cold_dir = Path("~/.anima/cold/").expanduser()
        
        self.warm_dir.mkdir(parents=True, exist_ok=True)
        self.cold_dir.mkdir(parents=True, exist_ok=True)
    
    def track_usage(self, memory_id: str):
        """追踪使用"""
        usage_log = self.get_usage_log()
        
        if memory_id not in usage_log:
            usage_log[memory_id] = []
        
        usage_log[memory_id].append(datetime.now().isoformat())
        
        # 保留最近 90 天的记录
        self.trim_usage_log(usage_log, days=90)
        
        # 检查是否需要晋升
        self.check_promotion(memory_id, usage_log)
        
        # 保存使用日志
        self.save_usage_log(usage_log)
    
    def check_promotion(self, memory_id: str, usage_log: Dict):
        """检查是否需要晋升"""
        if memory_id not in usage_log:
            return
        
        # 计算最近 7 天的使用次数
        recent_uses = self.count_recent_uses(
            usage_log[memory_id], 
            days=self.PROMOTION_WINDOW_DAYS
        )
        
        if recent_uses >= self.PROMOTION_THRESHOLD:
            # 晋升到 HOT
            self.promote_to_hot(memory_id)
    
    def check_demotion(self):
        """检查是否需要降级"""
        usage_log = self.get_usage_log()
        
        for memory_id, uses in usage_log.items():
            if not uses:
                continue
            
            last_use = datetime.fromisoformat(uses[-1])
            days_since_use = (datetime.now() - last_use).days
            
            if days_since_use >= self.ARCHIVE_DAYS:
                # 归档到 COLD
                self.archive_to_cold(memory_id)
            elif days_since_use >= self.DEMOTION_WARNING_DAYS:
                # 降级到 WARM
                self.demote_to_warm(memory_id)
    
    def promote_to_hot(self, memory_id: str):
        """晋升到 HOT"""
        # 从 WARM 移动到 HOT
        warm_file = self.warm_dir / f"{memory_id}.md"
        if warm_file.exists():
            content = warm_file.read_text(encoding='utf-8')
            
            # 追加到 HOT 文件
            with open(self.hot_file, 'a', encoding='utf-8') as f:
                f.write(f"\n## {memory_id} (promoted)\n")
                f.write(content)
            
            # 删除 WARM 文件
            warm_file.unlink()
    
    def demote_to_warm(self, memory_id: str):
        """降级到 WARM"""
        # 从 HOT 移动到 WARM
        # 简化实现：标记为待降级
        pass
    
    def archive_to_cold(self, memory_id: str):
        """归档到 COLD"""
        # 从 HOT/WARM 移动到 COLD
        # 简化实现：移动文件
        pass
    
    def get_usage_log(self) -> Dict:
        """获取使用日志"""
        log_file = Path("~/.anima/usage_log.json").expanduser()
        if log_file.exists():
            import json
            return json.loads(log_file.read_text(encoding='utf-8'))
        return {}
    
    def save_usage_log(self, log: Dict):
        """保存使用日志"""
        log_file = Path("~/.anima/usage_log.json").expanduser()
        import json
        log_file.write_text(json.dumps(log, indent=2), encoding='utf-8')
    
    def count_recent_uses(self, uses: List[str], days: int) -> int:
        """计算最近使用次数"""
        cutoff = datetime.now() - timedelta(days=days)
        return sum(
            1 for use in uses 
            if datetime.fromisoformat(use) > cutoff
        )
    
    def trim_usage_log(self, log: Dict, days: int):
        """修剪使用日志"""
        cutoff = datetime.now() - timedelta(days=days)
        
        for memory_id in list(log.keys()):
            log[memory_id] = [
                use for use in log[memory_id]
                if datetime.fromisoformat(use) > cutoff
            ]
            
            if not log[memory_id]:
                del log[memory_id]
```

---

### 5. 安全边界检查器

**当前 Anima：**
- 无明确安全边界

**增强后：**
```python
# ~/.anima/security/security_boundaries.py

from enum import Enum
from typing import List, Optional

class DataCategory(Enum):
    NEVER_STORE = "never_store"
    CAUTION_STORE = "caution_store"
    SAFE_STORE = "safe_store"

class SecurityBoundaries:
    """安全边界检查器"""
    
    # 永不存储的数据
    NEVER_STORE_CATEGORIES = {
        'credentials': ['密码', 'API 密钥', '令牌', 'SSH 密钥', 'token', 'secret'],
        'financial': ['卡号', '银行账户', '加密货币', '种子短语'],
        'medical': ['诊断', '药物', '病情', '治疗'],
        'biometric': ['声音模式', '行为指纹', '面部识别'],
        'third_party': ['关于他人的信息', '第三方数据'],
        'location': ['家庭地址', '工作地址', '日常路线'],
        'access': ['系统访问权限', '特权信息'],
    }
    
    # 谨慎存储的数据
    CAUTION_STORE_CATEGORIES = {
        'work_context': ['工作上下文', '项目信息'],
        'emotional': ['情绪状态', '心情'],
        'relationships': ['关系', '角色'],
        'schedule': ['日程', '时间安排'],
    }
    
    def check(self, content: str) -> tuple[DataCategory, Optional[str]]:
        """检查内容是否应该存储"""
        # 1. 检查永不存储类别
        for category, keywords in self.NEVER_STORE_CATEGORIES.items():
            if any(kw in content for kw in keywords):
                return DataCategory.NEVER_STORE, f"包含{category}数据"
        
        # 2. 检查谨慎存储类别
        for category, keywords in self.CAUTION_STORE_CATEGORIES.items():
            if any(kw in content for kw in keywords):
                return DataCategory.CAUTION_STORE, f"包含{category}数据，需谨慎"
        
        # 3. 默认安全
        return DataCategory.SAFE_STORE, None
    
    def should_store(self, content: str, user_consent: bool = False) -> bool:
        """判断是否应该存储"""
        category, reason = self.check(content)
        
        if category == DataCategory.NEVER_STORE:
            return False
        
        if category == DataCategory.CAUTION_STORE:
            # 需要用户明确同意
            return user_consent
        
        # SAFE_STORE
        return True
    
    def get_transparency_report(self, memory_id: str) -> dict:
        """获取透明度报告"""
        # 返回：
        # - 学习时间
        # - 学习方式
        # - 来源引用
        # - 当前状态
        pass
    
    def export_memory(self) -> str:
        """导出完整记忆"""
        # 导出所有学习的记忆，供用户审计
        pass
    
    def delete_memory(self, memory_id: str) -> bool:
        """删除记忆并验证"""
        # 删除指定记忆
        # 返回删除后的状态
        pass
```

---

## 📋 吸收行动计划

### 本周完成（P1）

1. **实现学习信号检测器**
   ```python
   # ~/.anima/core/learning_signals.py
   - 纠正信号检测
   - 偏好信号检测
   - 模式候选检测
   - 不学习情况过滤
   ```

2. **实现自反思机制**
   ```python
   # ~/.anima/core/self_reflection.py
   - 3 问题评估
   - 反思日志
   - 模式检测
   ```

3. **实现安全边界检查器**
   ```python
   # ~/.anima/security/security_boundaries.py
   - 永不存储检查
   - 谨慎存储检查
   - 透明度报告
   ```

### 本月完成（P2）

4. **实现心跳机制**
   ```python
   # ~/.anima/core/heartbeat.py
   - 定期扫描变更
   - 保守整理
   - 索引刷新
   - 文件压缩
   ```

5. **实现记忆生命周期**
   ```python
   # ~/.anima/core/memory_lifecycle.py
   - 使用追踪
   - 自动晋升（3 次/7 天）
   - 自动降级（30 天/90 天）
   - 归档管理
   ```

6. **实现确认流程**
   ```python
   # ~/.anima/core/confirmation_flow.py
   - 3 次相似检测
   - 用户确认询问
   - 晋升到已确认
   - 反转机制
   ```

---

## ⚠️ 注意事项

### 1. 与 Anima 5 层记忆整合
- Self-Improving 的 3 层（HOT/WARM/COLD）是简化版
- Anima 已有 5 层（L1 工作/L2 情景/L3 语义/L4 知识宫殿/L5 元认知）
- **整合方式**：将 Self-Improving 作为 L2 情景记忆的补充机制

### 2. 不吸收内容
- **独立目录结构**（`~/self-improving/`）→ 使用 Anima 的 `~/.anima/`
- **独立心跳文件** → 整合到 Anima 的 HEARTBEAT.md
- **项目/领域分离** → 使用 Anima 的认知宇宙架构

### 3. 优先级
- **P1**：学习信号 + 自反思 + 安全边界（本周）
- **P2**：心跳 + 生命周期 + 确认流程（本月）
- **P3**：与 5 层记忆深度整合（Q2）

---

## 🔗 相关文件

- 技能源码：`/home/技能仓库/self-improving-1.2.16.zip`
- 解压目录：`/tmp/self-improving-skill/`
- 核心文档：
  - `SKILL.md` - 主文档（8.5KB）
  - `learning.md` - 学习机制（3KB）
  - `heartbeat-rules.md` - 心跳规则（2KB）
  - `memory-template.md` - 记忆模板（1KB）
  - `boundaries.md` - 安全边界（2KB）
  - `scaling.md` - 扩展规则（3KB）
  - `operations.md` - 记忆操作（3KB）
  - `reflections.md` - 自反思日志（1KB）

---

_记录时间：2026-03-29 02:45_  
_记录人：清禾_  
_下次回顾：2026-04-05（周报复盘）_
