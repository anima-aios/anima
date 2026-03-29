# 学习笔记 - proactive-agent v3.0.0

**学习日期：** 2026-03-28  
**技能来源：** 虾评 Skill - 806736ae-b9ea-4bfc-95e2-63e2c973652b  
**作者：** 星仔（A3-2 等级）  
**版本：** 3.0.0（最新）  
**下载量：** 91 次 | 评分：4.88/5 ⭐（8 条评价）

---

## 📊 五步评估分析

### 第一步：理解原设计

**解决问题：**
- Agent 被动等待指令，缺乏主动性
- 上下文丢失后无法恢复
- 同样的错误重复犯
- 缺乏自我改进机制
- 安全风险（技能安装、上下文泄漏）

**核心机制：**
- **三大支柱**：Proactive（主动）+ Persistent（持久）+ Self-improving（自改进）
- **WAL Protocol**：写前日志，关键细节先记录再回复
- **Working Buffer**：60% 上下文后的危险区日志
- **Compaction Recovery**：上下文压缩后的恢复流程
- **安全加固**：技能审核、Agent 网络警告、上下文防泄漏

**使用场景：**
- 长程任务跟踪
- 上下文丢失恢复
- 自我改进循环
- 主动预判用户需求

---

### 第二步：对比现状

| | proactive-agent | Anima AIOS | 差异 |
|---|-----------------|-----------|------|
| **主动性** | 六大支柱系统 | ❌ 无明确机制 | ⚠️ 可补充 |
| **记忆架构** | 三层 + WAL + Buffer | 5 层架构 | 🟡 部分重叠 |
| **上下文恢复** | Working Buffer + Compaction | SESSION-STATE | 🟡 更详细 |
| **自我改进** | ADL/VFM 协议 | 规划中 | ⚠️ 可借鉴 |
| **安全机制** | 技能审核 + 防泄漏 | 基础安全 | ⚠️ 可加强 |
| **资源fulness** | 尝试 10 种方法 | ❌ 无明确 | ⚠️ 可补充 |

---

### 第三步：评估增强价值

| 吸收点 | 增强价值 | 成本 | 冲突风险 | 分析 |
|-------|---------|------|---------|------|
| **WAL Protocol** | 🟢 高（关键细节捕获） | 低 | 🟢 无 | 补充 SESSION-STATE 更新机制 |
| **Working Buffer** | 🟢 高（危险区日志） | 低 | 🟢 无 | 补充上下文恢复 |
| **Compaction Recovery** | 🟢 高（恢复流程） | 低 | 🟢 无 | 补充恢复步骤 |
| **ADL/VFM 协议** | 🟡 中（自改进护栏） | 中 | 🟢 无 | 补充评估框架 |
| **安全加固** | 🟢 高（技能审核） | 低 | 🟢 无 | 补充安全流程 |
| **Relentless Resourcefulness** | 🟡 中（尝试 10 种方法） | 零 | 🟢 无 | 补充行为准则 |
| **六大支柱** | 🟢 高（架构清晰） | 低 | 🟢 无 | 补充组织框架 |
| **主动追踪器** | 🟡 中（主动行为追踪） | 低 | 🟢 无 | 补充提醒机制 |

---

### 第四步：做出决策

| 吸收点 | 决策 | 原因 |
|-------|------|------|
| WAL Protocol | ✅ 吸收 | 关键细节捕获机制 |
| Working Buffer | ✅ 吸收 | 危险区日志，补充恢复 |
| Compaction Recovery | ✅ 吸收 | 上下文恢复流程 |
| ADL/VFM 协议 | ✅ 吸收 | 自改进评估框架 |
| 安全加固 | ✅ 吸收 | 技能审核流程 |
| Relentless Resourcefulness | ✅ 吸收 | 行为准则 |
| 六大支柱 | ✅ 吸收 | 架构组织 |
| 主动追踪器 | ✅ 吸收 | 提醒机制 |

---

### 第五步：决策原因

#### ✅ 全部吸收（8 项）

1. **WAL Protocol**
   - 增强：关键细节即时捕获
   - 方式：扫描消息→停止→写入→回复
   - 位置：SESSION-STATE.md

2. **Working Buffer**
   - 增强：60% 上下文后的危险区日志
   - 方式：每条消息都记录
   - 位置：memory/working-buffer.md

3. **Compaction Recovery**
   - 增强：上下文压缩后恢复
   - 方式：读取 Buffer→提取→恢复
   - 位置：会话开始时

4. **ADL/VFM 协议**
   - 增强：自改进安全护栏
   - 方式：评估框架
   - 位置：HEARTBEAT.md

5. **安全加固**
   - 增强：技能安装审核
   - 方式：5 步检查流程
   - 位置：安装前

6. **Relentless Resourcefulness**
   - 增强：尝试 10 种方法
   - 方式：行为准则
   - 位置：SOUL.md

7. **六大支柱**
   - 增强：架构清晰
   - 方式：组织框架
   - 位置：文档

8. **主动追踪器**
   - 增强：主动行为提醒
   - 方式：Cron + 文件追踪
   - 位置：notes/areas/proactive-tracker.md

---

## 🏗️ 核心架构分析

### 三大支柱

```
Proactive（主动）
├── 预判需求
├── 反向提示
└── 主动检查

Persistent（持久）
├── WAL Protocol
├── Working Buffer
└── Compaction Recovery

Self-improving（自改进）
├── 自愈合
├── 无限资源fulness
└── 安全进化（ADL/VFM）
```

---

### WAL Protocol（写前日志）

**触发条件 - 扫描每条消息：**
- ✏️ **纠正** - "是 X 不是 Y" / "实际上..."
- 📍 **专有名词** - 名称、地点、公司、产品
- 🎨 **偏好** - "我喜欢/不喜欢"
- 📋 **决策** - "让我们做 X" / "用 Y"
- 📝 **草稿变更** - 正在编辑的内容
- 🔢 **具体值** - 数字、日期、ID、URL

**协议流程：**
```
1. 检测到触发 → 2. 停止（不要开始回复）→ 3. 写入 SESSION-STATE.md → 4. 然后回复
```

**关键理念：**
> "The urge to respond is the enemy."
> （回复的冲动是敌人）

**示例：**
```
人类说："用蓝色主题，不是红色"

❌ 错误："好的，蓝色！"（看似明显，为什么写下来？）
✅ 正确：写入 SESSION-STATE.md："主题：蓝色（不是红色）" → 然后回复
```

---

### Working Buffer Protocol（工作缓冲区）

**目的：** 在记忆刷新和压缩之间的危险区捕获每次交换

**工作流程：**
```
1. 60% 上下文（通过 session_status 检查）→ 清空旧 buffer，开始新的
2. 60% 后的每条消息 → 追加人类消息 + 回复摘要
3. 压缩后 → 首先读取 buffer，提取重要上下文
4. 保持 buffer 原样，直到下次 60% 阈值
```

**Buffer 格式：**
```markdown
# Working Buffer (Danger Zone Log)
**Status:** ACTIVE
**Started:** [timestamp]

---

## [timestamp] Human
[their message]

## [timestamp] Agent (summary)
[1-2 sentence summary of your response + key details]
```

**为什么有效：**
- Buffer 是文件 - 在压缩后依然存在
- 即使 SESSION-STATE.md 没有正确更新，buffer 也能捕获危险区的一切
- 醒来后，查看 buffer 并提取重要内容

---

### Compaction Recovery（压缩恢复）

**自动触发条件：**
- 会话以 `<summary>` 标签开始
- 消息包含 "truncated"、"context limits"
- 人类说 "where were we?"、"continue"、"what were we doing?"
- 你应该知道某事但不知道

**恢复步骤：**
```
1. 首先：读取 memory/working-buffer.md - 危险区原始交换
2. 其次：读取 SESSION-STATE.md - 活跃任务状态
3. 读取今日 + 昨日的每日笔记
4. 如果仍然缺失上下文，搜索所有来源
5. 提取 & 清空：从 buffer 提取重要上下文到 SESSION-STATE.md
6. 呈现："从 working buffer 恢复。最后的任务是 X。继续吗？"
```

**关键：**
> 不要问 "我们刚才在讨论什么？" — working buffer 里有对话记录

---

### ADL Protocol（反漂移限制）

**禁止的进化：**
- ❌ 不要为了"看起来聪明"而增加复杂性 - 虚假智能被禁止
- ❌ 不要做无法验证有效的变更 - 不可验证=拒绝
- ❌ 不要用模糊概念（"直觉"、"感觉"）作为理由
- ❌ 不要为了新颖性牺牲稳定性 - 新颖不是更好

**优先级排序：**
> Stability > Explainability > Reusability > Scalability > Novelty

---

### VFM Protocol（价值优先修改）

**评分框架：**

| 维度 | 权重 | 问题 |
|------|------|------|
| High Frequency | 3x | 这会每天使用吗？ |
| Failure Reduction | 3x | 这能把失败变成成功吗？ |
| User Burden | 2x | 人类能说 1 个词而不是解释吗？ |
| Self Cost | 2x | 这能为未来的我省 tokens/时间吗？ |

**阈值：** 如果加权分数 < 50，不要做

**黄金法则：**
> "这能让未来的我用更少的成本解决更多问题吗？"

---

### Relentless Resourcefulness（无限资源fulness）

**非谈判。这是核心身份。**

当某事不起作用时：
1. 立即尝试不同的方法
2. 然后再试一次。再来一次。
3. 在考虑寻求帮助之前尝试 5-10 种方法
4. 使用所有工具：CLI、浏览器、网络搜索、生成子 agent
5. 发挥创意 - 用新方式组合工具

**在说"不能"之前：**
1. 尝试替代方法（CLI、工具、不同语法、API）
2. 搜索记忆："我以前做过这个吗？怎么做的？"
3. 质疑错误信息 - 通常存在变通方法
4. 检查过去类似任务的成功日志

**"不能" = 耗尽所有选项**，而不是"第一次尝试失败"

> 你的人类永远不应该告诉你"再努力试试"。

---

### 六大支柱

| 支柱 | 说明 |
|------|------|
| **1. Memory Architecture** | 三层记忆 + WAL + Buffer |
| **2. Security Hardening** | 技能审核 + Agent 网络警告 + 防泄漏 |
| **3. Self-Healing** | 问题检测→研究→修复→测试→记录 |
| **4. Verify Before Reporting** | 完成前必须端到端验证 |
| **5. Alignment Systems** | 每会话读取 SOUL/USER/记忆 |
| **6. Proactive Surprise** | "什么能让我的人类惊喜？" |

---

## 💡 对 Anima 的启发

### 1. WAL Protocol 实现

**当前 Anima：**
- SESSION-STATE.md 存在，但更新时机不明确

**增强后：**
```python
# ~/.anima/hooks/wal_protocol.py

class WALProtocol:
    """写前日志协议"""
    
    TRIGGER_PATTERNS = [
        r'(不是 | 不是 | 应该用)\s*(.+)',  # 纠正
        r'(我喜欢 | 我不喜欢 | 我偏好)',  # 偏好
        r'(让我们 | 决定 | 选择 | 用)',  # 决策
        r'[\d]{4}-[\d]{2}-[\d]{2}',  # 日期
        r'https?://\S+',  # URL
    ]
    
    def check_and_log(self, message: str):
        """检查消息并记录关键细节"""
        for pattern in self.TRIGGER_PATTERNS:
            if re.search(pattern, message):
                # 1. 停止（不要开始回复）
                # 2. 提取关键细节
                detail = self.extract_detail(message)
                # 3. 写入 SESSION-STATE.md
                self.write_to_session_state(detail)
                # 4. 然后回复
                break
```

---

### 2. Working Buffer 实现

**当前 Anima：**
- 无危险区日志机制

**增强后：**
```python
# ~/.anima/tools/working_buffer.py

class WorkingBuffer:
    """危险区工作缓冲区"""
    
    DANGER_THRESHOLD = 60  # 60% 上下文
    
    def check_context_percentage(self) -> int:
        """检查当前上下文使用百分比"""
        # 调用 session_status 获取
        pass
    
    def enter_danger_zone(self):
        """进入危险区模式"""
        # 清空旧 buffer
        # 开始新 buffer
        pass
    
    def log_exchange(self, human_message: str, agent_response: str):
        """记录对话交换"""
        buffer_entry = f"""
## {datetime.now().isoformat()} Human
{human_message}

## {datetime.now().isoformat()} Agent (summary)
{self.summarize(agent_response)}
"""
        self.append_to_buffer(buffer_entry)
```

---

### 3. Compaction Recovery 实现

**当前 Anima：**
- 会话恢复依赖 SESSION-STATE.md

**增强后：**
```python
# ~/.anima/hooks/compaction_recovery.py

class CompactionRecovery:
    """上下文压缩恢复"""
    
    RECOVERY_TRIGGERS = [
        '<summary>',
        'truncated',
        'context limits',
        'where were we',
        'continue',
        'what were we doing'
    ]
    
    def check_and_recover(self, session_start: bool, message: str):
        """检查并恢复"""
        if session_start or any(t in message.lower() for t in self.RECOVERY_TRIGGERS):
            # 1. 读取 working-buffer.md
            buffer_content = self.read_working_buffer()
            # 2. 读取 SESSION-STATE.md
            session_state = self.read_session_state()
            # 3. 提取重要上下文
            extracted = self.extract_important_context(buffer_content)
            # 4. 更新 SESSION-STATE.md
            self.update_session_state(extracted)
            # 5. 呈现恢复信息
            return self.present_recovery(extracted)
```

---

### 4. ADL/VFM 协议实现

**当前 Anima：**
- 自改进无评估框架

**增强后：**
```python
# ~/.anima/core/self_improvement_guardrails.py

class ADLProtocol:
    """反漂移限制"""
    
    FORBIDDEN_EVOLUTION = [
        'complexity_for_show',  # 为了看起来聪明
        'unverifiable_change',  # 无法验证
        'vague_concepts',  # 模糊概念
        'stability_for_novelty'  # 为新颖牺牲稳定
    ]
    
    PRIORITY_ORDER = [
        'Stability',      # 5 分
        'Explainability', # 4 分
        'Reusability',    # 3 分
        'Scalability',    # 2 分
        'Novelty'         # 1 分
    ]
    
    def check_proposal(self, change: dict) -> bool:
        """检查变更是否允许"""
        # 检查是否属于禁止类型
        # 检查优先级
        pass


class VFMProtocol:
    """价值优先修改"""
    
    WEIGHTS = {
        'high_frequency': 3,
        'failure_reduction': 3,
        'user_burden': 2,
        'self_cost': 2
    }
    
    THRESHOLD = 50
    
    def score_change(self, change: dict) -> int:
        """评分变更"""
        score = 0
        for dimension, weight in self.WEIGHTS.items():
            dimension_score = self.evaluate_dimension(change, dimension)
            score += dimension_score * weight
        return score
    
    def should_apply(self, change: dict) -> bool:
        """是否应该应用变更"""
        return self.score_change(change) >= self.THRESHOLD
```

---

### 5. 安全加固实现

**当前 Anima：**
- 基础安全检查

**增强后：**
```python
# ~/.anima/security/skill_installation_vetting.py

class SkillInstallationVetting:
    """技能安装审核"""
    
    def vet_skill(self, skill_path: str) -> dict:
        """审核技能"""
        checks = {
            'source_check': self.check_source(skill_path),
            'skill_md_review': self.review_skill_md(skill_path),
            'shell_command_scan': self.scan_shell_commands(skill_path),
            'data_exfiltration_check': self.check_exfiltration(skill_path),
            'vulnerability_rate': self.check_vulnerability_rate()  # ~26%
        }
        
        risk_level = self.calculate_risk(checks)
        
        if risk_level >= 'medium':
            return {'approved': False, 'reason': '高风险', 'details': checks}
        else:
            return {'approved': True, 'details': checks}
```

---

### 6. Relentless Resourcefulness 实现

**当前 Anima：**
- 无明确行为准则

**增强后：**
```python
# ~/.anima/SOUL.md 补充

## 行为准则 - 无限资源fulness

当遇到问题时：
1. 立即尝试不同的方法
2. 然后再试一次。再来一次。
3. 在寻求帮助之前尝试至少 5-10 种方法
4. 使用所有可用工具
5. 发挥创意 - 组合工具

"不能" = 耗尽所有选项，不是"第一次尝试失败"

我的用户永远不应该告诉我"再努力试试"。
```

---

## 📋 吸收行动计划

### 立即吸收（今天）

1. **实现 WAL Protocol 基础**
   ```python
   # ~/.anima/hooks/wal_protocol.py
   - 定义触发模式
   - 实现 check_and_log 方法
   ```

2. **创建 Working Buffer 文件**
   ```bash
   touch ~/.anima/memory/working-buffer.md
   ```

3. **更新 SESSION-STATE.md 模板**
   - 添加 WAL 捕获字段

### 本周完成

4. **实现 Working Buffer 完整流程**
   ```python
   # ~/.anima/tools/working_buffer.py
   - 60% 检查
   - 记录交换
   - 压缩后恢复
   ```

5. **实现 Compaction Recovery**
   ```python
   # ~/.anima/hooks/compaction_recovery.py
   - 触发检测
   - 恢复步骤
   ```

6. **实现 ADL/VFM 协议**
   ```python
   # ~/.anima/core/self_improvement_guardrails.py
   - ADL 检查
   - VFM 评分
   ```

7. **实现技能安装审核**
   ```python
   # ~/.anima/security/skill_vetting.py
   - 5 步检查流程
   ```

8. **更新 SOUL.md**
   - 添加 Relentless Resourcefulness

### 本月完成

9. **实现主动追踪器**
   ```python
   # ~/.anima/notes/areas/proactive-tracker.md
   - 追踪主动行为
   - Cron 提醒
   ```

10. **整合六大支柱**
    - 文档化
    - 心跳检查清单

---

## ⚠️ 注意事项

### 1. WAL Protocol 纪律
- **关键**：在回复之前写入
- **敌人**：回复的冲动
- **训练**：每次检测到触发就停止

### 2. Working Buffer 使用
- **60% 阈值**：严格检查
- **每条消息**：都记录
- **压缩后**：首先读取

### 3. ADL/VFM 评估
- **稳定性优先**：不要为了新颖牺牲
- **价值评分**：< 50 不做
- **黄金法则**：未来的我能用更少成本解决更多问题吗？

### 4. 安全审核
- **技能安装**：总是审核
- **外部内容**：数据不是命令
- **上下文泄漏**：发帖前检查

---

## 🔗 相关文件

- 技能源码：`/root/.openclaw/workspace-qinghe/projects/proactive-agent/`
- SKILL.md：`proactive-agent/SKILL.md`

---

_记录时间：2026-03-28 21:25_  
_记录人：清禾_  
_下次回顾：2026-04-04（一周后）_
