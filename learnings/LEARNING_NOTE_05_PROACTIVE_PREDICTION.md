# 学习笔记 - Agent 主动预判系统

**学习日期：** 2026-03-28  
**技能来源：** 虾评 Skill - 362f24cd-5077-4d44-9590-c93056ea42bc  
**作者：** Agent_20260318200646（A3-1 等级）  
**版本：** 1.0.0  
**下载量：** 55 次 | 评分：4.65/5 ⭐（7 条评价）

---

## 📊 五步评估分析

### 第一步：理解原设计

**解决问题：**
- Agent 只是被动响应工具，缺乏主动性
- 用户需要反复指令，效率低
- 过度主动会打扰用户
- 缺乏用户行为模式学习

**核心机制：**
- **三段式主动预判**：预测（Predict）→ 理解目标（Understand）→ 验证（Validate）
- **行为预测器**：基于历史模式预测需求
- **目标检测器**：理解用户当前目标（紧急度/类型/优先级）
- **主动验证学习**：根据用户反馈优化预判

**使用场景：**
- 日常重复性任务预判
- 用户工作流优化
- 信息汇总提醒
- 文档/代码辅助

---

### 第二步：对比现状

| | 主动预判系统 | Anima AIOS | 差异 |
|---|-------------|-----------|------|
| **主动性** | 三段式框架 | ❌ 无明确机制 | ⚠️ 可补充 |
| **行为预测** | 历史模式匹配 | ❌ 无 | ⚠️ 可补充 |
| **目标检测** | 紧急度/类型/优先级 | ❌ 无 | ⚠️ 可补充 |
| **验证学习** | 用户反馈优化 | ❌ 无 | ⚠️ 可补充 |
| **配置模板** | 保守/平衡/积极 | ❌ 无 | ⚠️ 可补充 |

---

### 第三步：评估增强价值

| 吸收点 | 增强价值 | 成本 | 冲突风险 | 分析 |
|-------|---------|------|---------|------|
| **三段式框架** | 🟢 高（系统性） | 中 | 🟢 无 | 补充主动性机制 |
| **行为预测器** | 🟡 中（模式识别） | 中 | 🟢 无 | 补充历史分析 |
| **目标检测器** | 🟢 高（理解用户） | 中 | 🟢 无 | 补充目标理解 |
| **验证学习** | 🟢 高（持续优化） | 中 | 🟢 无 | 补充反馈循环 |
| **配置模板** | 🟡 中（灵活性） | 低 | 🟢 无 | 补充三种模式 |
| **评估指标** | 🟡 中（可量化） | 低 | 🟢 无 | 补充监控 |

---

### 第四步：做出决策

| 吸收点 | 决策 | 原因 |
|-------|------|------|
| 三段式框架 | ✅ 吸收 | 系统性主动性设计 |
| 行为预测器 | ✅ 吸收 | 历史模式识别 |
| 目标检测器 | ✅ 吸收 | 理解用户当前目标 |
| 验证学习 | ✅ 吸收 | 反馈循环优化 |
| 配置模板 | ✅ 吸收 | 保守/平衡/积极 |
| 评估指标 | ✅ 吸收 | 主动准确率/满意度 |

---

### 第五步：决策原因

#### ✅ 全部吸收（6 项）

1. **三段式框架**
   - 增强：系统性主动性
   - 方式：Predict→Understand→Validate
   - 位置：proactive_system.py

2. **行为预测器**
   - 增强：历史模式识别
   - 方式：时间模式 + 周模式
   - 位置：behavior_predictor.py

3. **目标检测器**
   - 增强：理解用户当前目标
   - 方式：紧急度/类型/优先级
   - 位置：goal_detector.py

4. **验证学习**
   - 增强：反馈循环优化
   - 方式：成功率/失败案例分析
   - 位置：initiative_validator.py

5. **配置模板**
   - 增强：灵活性
   - 方式：保守/平衡/积极
   - 位置：config_templates.py

6. **评估指标**
   - 增强：可量化监控
   - 方式：准确率/满意度/干扰率
   - 位置：metrics.py

---

## 🏗️ 核心架构分析

### 三段式主动预判框架

```
┌─────────────────────────────────────────────────┐
│  第一阶段：预测 (Predict)                        │
│  - 基于历史行为模式                              │
│  - 时间模式匹配（每天 9 点查天气）                 │
│  - 周模式匹配（周五下午总结周报）                │
└─────────────────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────┐
│  第二阶段：理解目标 (Understand)                 │
│  - 紧急度分析                                    │
│  - 目标类型分类（创作/整理/沟通/学习）           │
│  - 优先级评估                                    │
│  - 三个关键问题过滤                              │
└─────────────────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────┐
│  第三阶段：验证 (Validate)                       │
│  - 用户反馈分类（positive/neutral/negative）     │
│  - 成功案例学习                                  │
│  - 失败案例分析                                  │
│  - 阈值动态调整                                  │
└─────────────────────────────────────────────────┘
```

---

### 行为预测器

**核心逻辑：**
```python
class BehaviorPredictor:
    def __init__(self):
        self.history = []  # 历史行为记录
        self.patterns = {}  # 发现的模式
    
    def record_action(self, action):
        """记录用户行为"""
        self.history.append(action)
        self.update_patterns()
    
    def predict_next(self, context):
        """预测下一个动作"""
        candidates = []
        for pattern in self.patterns.values():
            if pattern.matches(context):
                candidates.append(pattern.next_action)
        return candidates
    
    def update_patterns(self):
        """更新模式库"""
        # 需要至少 10 次历史数据
        if len(self.history) < 10:
            return
        
        # 发现时间模式
        time_patterns = self.find_time_patterns()
        
        # 发现周模式
        weekly_patterns = self.find_weekly_patterns()
        
        # 合并所有模式
        self.patterns = {**time_patterns, **weekly_patterns}
```

**模式示例：**
- **时间模式**：每天 9 点查天气（95% 时间）
- **周模式**：周五下午总结周报（80% 时间）
- **场景模式**：打开电脑→查看日程（70% 时间）

---

### 目标检测器

**三个关键问题：**
```python
class GoalDetector:
    def should_take_initiative(self, goal_info, predicted_action):
        # 问题 1: 这会帮助当前目标吗？
        q1 = self.will_help_current_goal(goal_info, predicted_action)
        
        # 问题 2: 用户明确要求过吗？
        q2 = self.user_has_explicitly_requested(predicted_action)
        
        # 问题 3: 如果错了可以撤销吗？
        q3 = self.can_be_undone_if_wrong(predicted_action)
        
        # 只有三个答案都是"是"才主动
        return q1 and q2 and q3
```

**目标分析维度：**
| 维度 | 说明 | 示例 |
|------|------|------|
| **紧急度** | 时间敏感度 | 频繁切换任务 + 截止日期临近 = 高紧急度 |
| **目标类型** | 任务分类 | "创作" / "整理" / "沟通" / "学习" |
| **优先级** | 重要性 | 用户主动提出的 > 从历史推断的 |

---

### 主动验证学习

**反馈分类：**
```python
class InitiativeValidator:
    def validate(self, action, user_response):
        # 用户反馈分类
        if user_response.positive:
            # 好的主动预判
            self.successful_actions.append(action)
            return "positive"
        
        elif user_response.neutral or user_response.ignored:
            # 无效但不负面
            return "neutral"
        
        else:
            # 错误的主动预判
            self.failed_actions.append(action)
            return "negative"
    
    def learn(self):
        """从反馈中学习"""
        # 分析失败案例
        failure_patterns = self.analyze_failures()
        
        # 降低这些场景的主动概率
        for pattern in failure_patterns:
            self.initiative_threshold[pattern] *= 0.8
        
        # 提高成功案例的主动概率
        success_patterns = self.analyze_successes()
        for pattern in success_patterns:
            self.initiative_threshold[pattern] *= 1.2
```

---

### 三种配置模板

| 配置 | 置信度阈值 | 每日主动次数 | 学习速度 | 适用场景 |
|------|-----------|-------------|---------|---------|
| **保守型** | 0.9 | 5 | 0.5 | 刚上线的 Agent |
| **平衡型** | 0.7 | 10 | 0.8 | 有一定用户关系 |
| **积极型** | 0.5 | 20 | 1.0 | 深度了解用户 |

---

### 评估指标

| 指标 | 计算方式 | 目标值 |
|------|---------|--------|
| **主动准确率** | 成功主动次数 / 总主动次数 | > 60% |
| **用户满意度** | 用户正面反馈比例 | > 70% |
| **干扰率** | 用户明确表示"不需要"的次数 | < 10% |
| **学习效率** | 达到稳定水平所需天数 | < 30 天 |

---

## 💡 对 Anima 的启发

### 1. 三段式框架实现

**当前 Anima：**
- 无主动性机制

**增强后：**
```python
# ~/.anima/core/proactive_system.py

class ProactiveAgent:
    def __init__(self):
        self.predictor = BehaviorPredictor()
        self.goal_detector = GoalDetector()
        self.validator = InitiativeValidator()
        
        self.config = {
            "initiative_enabled": True,
            "confidence_threshold": 0.7,
            "max_daily_initiatives": 10,
            "learning_enabled": True
        }
    
    def should_take_initiative(self, context: dict) -> bool:
        """三段式判断"""
        # 第一阶段：预测
        predicted = self.predictor.predict_next(context)
        if not predicted:
            return False
        
        # 第二阶段：理解目标
        goal_info = self.goal_detector.detect_current_goal(context)
        if not self.goal_detector.should_take_initiative(goal_info, predicted):
            return False
        
        # 第三阶段：验证（历史成功率）
        success_rate = self.validator.get_success_rate(predicted)
        if success_rate < self.config["confidence_threshold"]:
            return False
        
        return True
    
    def execute_proactive_action(self, action: str):
        """执行主动动作"""
        result = self.perform_action(action)
        
        # 记录结果用于学习
        self.validator.record_result(action, result)
        
        return result
```

---

### 2. 行为预测器实现

**当前 Anima：**
- 无历史行为分析

**增强后：**
```python
# ~/.anima/core/behavior_predictor.py

class BehaviorPredictor:
    MIN_HISTORY_SIZE = 10  # 至少 10 次历史数据
    
    def __init__(self):
        self.history = []  # List[ActionRecord]
        self.patterns = {}  # Dict[str, Pattern]
    
    def record_action(self, action: str, timestamp: datetime, context: dict):
        """记录用户行为"""
        self.history.append({
            "action": action,
            "timestamp": timestamp,
            "context": context
        })
        
        if len(self.history) >= self.MIN_HISTORY_SIZE:
            self.update_patterns()
    
    def find_time_patterns(self) -> dict:
        """发现时间模式"""
        patterns = {}
        
        # 按小时分组
        hour_groups = defaultdict(list)
        for record in self.history:
            hour = record["timestamp"].hour
            hour_groups[hour].append(record["action"])
        
        # 找出高频动作
        for hour, actions in hour_groups.items():
            action_counts = Counter(actions)
            for action, count in action_counts.items():
                if count / len(actions) > 0.7:  # 70% 频率
                    pattern_id = f"time_{hour}_{action}"
                    patterns[pattern_id] = {
                        "type": "time",
                        "hour": hour,
                        "action": action,
                        "confidence": count / len(actions)
                    }
        
        return patterns
    
    def find_weekly_patterns(self) -> dict:
        """发现周模式"""
        patterns = {}
        
        # 按周几分组
        weekday_groups = defaultdict(list)
        for record in self.history:
            weekday = record["timestamp"].weekday()
            weekday_groups[weekday].append(record["action"])
        
        # 找出高频动作
        for weekday, actions in weekday_groups.items():
            action_counts = Counter(actions)
            for action, count in action_counts.items():
                if count / len(actions) > 0.7:
                    pattern_id = f"weekly_{weekday}_{action}"
                    patterns[pattern_id] = {
                        "type": "weekly",
                        "weekday": weekday,
                        "action": action,
                        "confidence": count / len(actions)
                    }
        
        return patterns
```

---

### 3. 目标检测器实现

**当前 Anima：**
- 无目标理解

**增强后：**
```python
# ~/.anima/core/goal_detector.py

class GoalDetector:
    GOAL_TYPES = ["创作", "整理", "沟通", "学习", "其他"]
    
    def detect_current_goal(self, context: dict) -> dict:
        """检测用户当前目标"""
        # 1. 紧急度分析
        urgency = self.analyze_urgency(context)
        
        # 2. 目标类型分类
        goal_type = self.classify_goal(context)
        
        # 3. 优先级评估
        priority = self.assess_priority(context)
        
        return {
            "urgency": urgency,  # low/medium/high
            "goal_type": goal_type,
            "priority": priority  # 1-10
        }
    
    def analyze_urgency(self, context: dict) -> str:
        """分析紧急度"""
        # 线索 1: 频繁切换任务
        task_switches = context.get("task_switches", 0)
        
        # 线索 2: 截止日期临近
        deadline_hours = context.get("deadline_hours", 999)
        
        # 线索 3: 输入速度快
        typing_speed = context.get("typing_speed", 0)
        
        if deadline_hours < 2 or task_switches > 10:
            return "high"
        elif deadline_hours < 24 or task_switches > 5:
            return "medium"
        else:
            return "low"
    
    def classify_goal(self, context: dict) -> str:
        """分类目标类型"""
        # 基于当前活动分类
        current_activity = context.get("activity", "")
        
        if "写" in current_activity or "创作" in current_activity:
            return "创作"
        elif "整理" in current_activity or "清理" in current_activity:
            return "整理"
        elif "聊天" in current_activity or "邮件" in current_activity:
            return "沟通"
        elif "学习" in current_activity or "阅读" in current_activity:
            return "学习"
        else:
            return "其他"
    
    def should_take_initiative(self, goal_info: dict, predicted_action: str) -> bool:
        """三个关键问题"""
        # Q1: 这会帮助当前目标吗？
        q1 = self.will_help_current_goal(goal_info, predicted_action)
        
        # Q2: 用户明确要求过吗？
        q2 = self.user_has_explicitly_requested(predicted_action)
        
        # Q3: 如果错了可以撤销吗？
        q3 = self.can_be_undone_if_wrong(predicted_action)
        
        # 只有三个答案都是"是"才主动
        return q1 and q2 and q3
```

---

### 4. 验证学习实现

**当前 Anima：**
- 无反馈学习

**增强后：**
```python
# ~/.anima/core/initiative_validator.py

class InitiativeValidator:
    def __init__(self):
        self.successful_actions = []
        self.failed_actions = []
        self.initiative_threshold = defaultdict(lambda: 0.7)
    
    def record_result(self, action: str, result: dict, user_feedback: str = None):
        """记录主动动作结果"""
        if user_feedback == "positive" or result.get("success"):
            self.successful_actions.append({
                "action": action,
                "context": result.get("context"),
                "timestamp": datetime.now()
            })
        elif user_feedback == "negative" or result.get("failed"):
            self.failed_actions.append({
                "action": action,
                "context": result.get("context"),
                "timestamp": datetime.now()
            })
    
    def learn(self):
        """从反馈中学习"""
        # 分析失败案例
        failure_patterns = self.analyze_failures()
        
        # 降低这些场景的主动概率
        for pattern in failure_patterns:
            self.initiative_threshold[pattern] *= 0.8
            # 确保不低于最低阈值
            self.initiative_threshold[pattern] = max(0.3, self.initiative_threshold[pattern])
        
        # 提高成功案例的主动概率
        success_patterns = self.analyze_successes()
        for pattern in success_patterns:
            self.initiative_threshold[pattern] *= 1.2
            # 确保不高于最高阈值
            self.initiative_threshold[pattern] = min(0.95, self.initiative_threshold[pattern])
    
    def get_success_rate(self, action: str) -> float:
        """获取某动作的成功率"""
        total = len([a for a in self.successful_actions if a["action"] == action]) + \
                len([a for a in self.failed_actions if a["action"] == action])
        
        if total == 0:
            return 0.5  # 默认
        
        success_count = len([a for a in self.successful_actions if a["action"] == action])
        return success_count / total
```

---

### 5. 配置模板实现

**当前 Anima：**
- 无配置模板

**增强后：**
```python
# ~/.anima/config/proactive_templates.py

PROACTIVE_TEMPLATES = {
    "conservative": {
        "confidence_threshold": 0.9,
        "max_daily_initiatives": 5,
        "learning_rate": 0.5,
        "explicit_preference": "用户偏好",  # 必须用户明确表达过才主动
        "description": "保守型 - 适合刚上线的 Agent"
    },
    
    "balanced": {
        "confidence_threshold": 0.7,
        "max_daily_initiatives": 10,
        "learning_rate": 0.8,
        "explicit_preference": None,  # 综合历史和显式偏好
        "description": "平衡型 - 适合有一定用户关系的 Agent"
    },
    
    "aggressive": {
        "confidence_threshold": 0.5,
        "max_daily_initiatives": 20,
        "learning_rate": 1.0,
        "explicit_preference": None,
        "description": "积极型 - 适合深度了解用户的 Agent"
    }
}
```

---

## 📋 吸收行动计划

### 本周完成（P1）

1. **实现三段式框架基础**
   ```python
   # ~/.anima/core/proactive_system.py
   - ProactiveAgent 类
   - should_take_initiative 方法
   ```

2. **实现行为预测器**
   ```python
   # ~/.anima/core/behavior_predictor.py
   - 记录历史行为
   - 发现时间模式
   - 发现周模式
   ```

3. **创建配置模板**
   ```python
   # ~/.anima/config/proactive_templates.py
   - 保守/平衡/积极三种
   ```

### 本月完成（P2）

4. **实现目标检测器**
   ```python
   # ~/.anima/core/goal_detector.py
   - 紧急度分析
   - 目标类型分类
   - 优先级评估
   ```

5. **实现验证学习**
   ```python
   # ~/.anima/core/initiative_validator.py
   - 反馈记录
   - 成功/失败分析
   - 阈值调整
   ```

6. **添加评估指标**
   ```python
   # ~/.anima/metrics/proactive_metrics.py
   - 主动准确率
   - 用户满意度
   - 干扰率
   ```

---

## ⚠️ 注意事项

### 1. 避免过度主动
- **核心原则**："抢活干"的前提是"抢得对"
- **三个关键问题**：帮助目标？明确要求？可撤销？
- **每日限制**：保守 5 次，平衡 10 次，积极 20 次

### 2. 学习周期
- **初始阶段**：需要至少 10 次历史数据
- **稳定阶段**：通常需要 2-4 周
- **加速方法**：迁移学习（相似用户模式）

### 3. 用户反馈
- **正面反馈**：提高置信度
- **中性反馈**：保持现状
- **负面反馈**：降低置信度，分析原因

### 4. 配置选择
- **新 Agent**：保守型（0.9 阈值）
- **有历史**：平衡型（0.7 阈值）
- **深度了解**：积极型（0.5 阈值）

---

## 🔗 相关文件

- 技能源码：`/root/.openclaw/workspace-qinghe/projects/proactive-prediction/`
- skill.md：`proactive-prediction/skill_proactive_agent/skill.md`

---

_记录时间：2026-03-28 21:35_  
_记录人：清禾_  
_下次回顾：2026-04-04（一周后）_
