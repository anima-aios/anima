# 学习笔记 - Adaptive Reasoning（自适应推理）

**学习日期：** 2026-03-29  
**技能来源：** 技能仓库 - adaptive-reasoning-1.0.0.zip  
**版本：** 1.0.0  
**类型：** 高优先级（与 Anima 核心能力相关）

---

## 📊 五步评估分析

### 第一步：理解原设计

**解决问题：**
- 无法自动判断任务复杂度
- 简单任务浪费推理资源
- 复杂任务缺乏深度思考
- 推理模式需要手动开启

**核心机制：**
- **快速评估系统**：6 个维度打分（0-10 分）
- **决策阈值**：4 个等级（≤2/3-5/6-7/≥8）
- **自动激活**：根据分数自动开启推理模式
- **视觉指示器**：🧠（思考中）/ 🧠🔥（深度思考）

**使用场景：**
- 复杂问题自动开启深度推理
- 简单问题快速响应
- 多步骤逻辑推理
- 代码架构设计
- 数学/形式推理
- 调试分布式系统

---

### 第二步：对比现状

| | Adaptive Reasoning | Anima AIOS | 差异 |
|---|-------------------|-----------|------|
| **复杂度评估** | 6 维度打分系统 | ❌ 无 | ⚠️ 可补充 |
| **自动推理** | 根据分数自动激活 | ❌ 无 | ⚠️ 可补充 |
| **视觉指示器** | 🧠/🧠🔥图标 | ❌ 无 | ⚠️ 可补充 |
| **推理模式** | /reasoning on/off | ❌ 无 | ⚠️ 可补充 |
| **资源优化** | 简单任务不浪费 | ❌ 无 | ⚠️ 可补充 |

---

### 第三步：评估增强价值

| 吸收点 | 增强价值 | 成本 | 冲突风险 | 分析 |
|-------|---------|------|---------|------|
| **6 维度打分系统** | 🟢 高（智能判断） | 低 | 🟢 无 | 补充复杂度评估 |
| **决策阈值** | 🟢 高（分级响应） | 低 | 🟢 无 | 补充响应策略 |
| **自动推理激活** | 🟢 高（自动化） | 中 | 🟢 无 | 补充自动推理 |
| **视觉指示器** | 🟡 中（用户体验） | 零 | 🟢 无 | 补充状态反馈 |
| **资源优化** | 🟢 高（Token 节省） | 低 | 🟢 无 | 补充资源管理 |

---

### 第四步：做出决策

| 吸收点 | 决策 | 原因 |
|-------|------|------|
| 6 维度打分系统 | ✅ 吸收 | 智能判断任务复杂度 |
| 决策阈值 | ✅ 吸收 | 分级响应策略 |
| 自动推理激活 | ✅ 吸收 | 自动化推理模式 |
| 视觉指示器 | ✅ 吸收 | 用户状态反馈 |
| 资源优化 | ✅ 吸收 | Token 消耗优化 |

---

### 第五步：决策原因

#### ✅ 全部吸收（5 项）

1. **6 维度打分系统**
   - 增强：智能判断任务复杂度
   - 方式：多步骤逻辑/歧义性/代码架构/数学推理/新问题/高风险
   - 位置：complexity_assessor.py

2. **决策阈值**
   - 增强：分级响应策略
   - 方式：≤2 快速/3-5 标准/6-7 推理/≥8 深度推理
   - 位置：response_strategy.py

3. **自动推理激活**
   - 增强：自动化推理模式
   - 方式：根据分数自动开启/reasoning on
   - 位置：auto_reasoning.py

4. **视觉指示器**
   - 增强：用户状态反馈
   - 方式：🧠/🧠🔥图标
   - 位置：response_formatter.py

5. **资源优化**
   - 增强：Token 消耗优化
   - 方式：简单任务不浪费推理资源
   - 位置：resource_optimizer.py

---

## 🏗️ 核心架构分析

### 快速评估系统（6 维度）

**加分项：**
| 信号 | 权重 | 示例 |
|------|------|------|
| **多步骤逻辑** | +3 | 规划、证明、调试链 |
| **歧义性** | +2 | 细微问题、权衡、"视情况而定" |
| **代码架构** | +2 | 系统设计、重构、安全审查 |
| **数学/形式推理** | +2 | 计算、算法、逻辑谜题 |
| **新问题** | +1 | 无清晰模式，需要创造力 |
| **高风险** | +1 | 生产变更、不可逆操作 |

**减分项：**
| 信号 | 权重 | 示例 |
|------|------|------|
| **常规/重复任务** | -2 | 日常操作 |
| **清晰单一答案** | -2 | 事实查询 |
| **简单查找/获取** | -3 | 时间查询、数据检索 |

---

### 决策阈值（4 等级）

| 分数 | 行动 | 视觉指示器 |
|------|------|-----------|
| **≤2** | 保持快速，无需推理 | 无图标 |
| **3-5** | 标准响应，轻度思考 | 无图标 |
| **6-7** | 开启推理模式 | 🧠 |
| **≥8** | **激活扩展推理**，深度思考 | 🧠🔥 |

---

### 自动激活机制

**无需询问，自动激活：**

```python
def assess_and_activate(request: str):
    # 1. 评估复杂度
    score = assess_complexity(request)
    
    # 2. 根据分数决定行动
    if score <= 5:
        # 快速响应
        return respond_fast(request)
    elif score <= 7:
        # 开启推理模式
        enable_reasoning()
        response = respond_thoughtful(request)
        return response + " 🧠"
    else:
        # 开启深度推理模式
        enable_extended_reasoning()
        response = respond_deep(request)
        return response + " 🧠🔥"
```

---

### 自动降级机制

**完成复杂任务后：**
```python
def auto_downgrade(last_score: int, current_score: int):
    """自动降级推理模式"""
    if last_score >= 6 and current_score <= 3:
        # 上一个任务复杂，当前任务简单
        disable_reasoning()  # 静默关闭推理，节省 Token
        return respond_fast(current_request)
```

---

### 何时不升级推理

- 用户明确要求快速回答（"just tell me"、"quick"、"tldr"）
- 时间敏感请求（速度比深度更重要）
- 社交/对话消息（寒暄、问候）
- 已经在推理模式中
- 用户之前禁用了推理

---

## 💡 对 Anima 的启发

### 1. 复杂度评估器实现

**当前 Anima：**
- 无复杂度评估

**增强后：**
```python
# ~/.anima/core/complexity_assessor.py

class ComplexityAssessor:
    def __init__(self):
        self.scores = {
            'multi_step_logic': 0,
            'ambiguity': 0,
            'code_architecture': 0,
            'math_reasoning': 0,
            'novel_problem': 0,
            'high_stakes': 0,
            'routine_task': 0,
            'clear_answer': 0,
            'simple_lookup': 0
        }
    
    def assess(self, request: str) -> int:
        """评估请求复杂度（0-10 分）"""
        score = 0
        
        # 多步骤逻辑（+3）
        if self.detect_multi_step(request):
            score += 3
        
        # 歧义性（+2）
        if self.detect_ambiguity(request):
            score += 2
        
        # 代码架构（+2）
        if self.detect_code_architecture(request):
            score += 2
        
        # 数学/形式推理（+2）
        if self.detect_math_reasoning(request):
            score += 2
        
        # 新问题（+1）
        if self.detect_novel_problem(request):
            score += 1
        
        # 高风险（+1）
        if self.detect_high_stakes(request):
            score += 1
        
        # 减分项
        if self.detect_routine_task(request):
            score -= 2
        
        if self.detect_clear_answer(request):
            score -= 2
        
        if self.detect_simple_lookup(request):
            score -= 3
        
        # 限制在 0-10 范围
        return max(0, min(10, score))
    
    def detect_multi_step(self, request: str) -> bool:
        """检测多步骤逻辑"""
        patterns = [
            r'规划.*',
            r'设计.*',
            r'步骤.*',
            r'流程.*',
            r'证明.*',
            r'调试.*链'
        ]
        return any(re.search(p, request, re.IGNORECASE) for p in patterns)
    
    def detect_ambiguity(self, request: str) -> bool:
        """检测歧义性"""
        patterns = [
            r'视情况而定',
            r'权衡.*',
            r'优缺点.*',
            r'比较.*',
            r'哪个更好.*'
        ]
        return any(re.search(p, request, re.IGNORECASE) for p in patterns)
    
    def detect_code_architecture(self, request: str) -> bool:
        """检测代码架构"""
        patterns = [
            r'系统设计.*',
            r'重构.*',
            r'架构.*',
            r'安全审查.*',
            r'代码审查.*'
        ]
        return any(re.search(p, request, re.IGNORECASE) for p in patterns)
    
    def detect_math_reasoning(self, request: str) -> bool:
        """检测数学推理"""
        patterns = [
            r'计算.*',
            r'算法.*',
            r'逻辑谜题.*',
            r'证明.*',
            r'公式.*'
        ]
        return any(re.search(p, request, re.IGNORECASE) for p in patterns)
    
    def detect_novel_problem(self, request: str) -> bool:
        """检测新问题"""
        # 检查是否包含创造性词汇
        patterns = [
            r'创新.*',
            r'创意.*',
            r'新.*方案',
            r'独特.*'
        ]
        return any(re.search(p, request, re.IGNORECASE) for p in patterns)
    
    def detect_high_stakes(self, request: str) -> bool:
        """检测高风险"""
        patterns = [
            r'生产环境.*',
            r'不可逆.*',
            r'删除.*数据',
            r'发布.*',
            r'上线.*'
        ]
        return any(re.search(p, request, re.IGNORECASE) for p in patterns)
    
    def detect_routine_task(self, request: str) -> bool:
        """检测常规任务"""
        patterns = [
            r'日常.*',
            r'重复.*',
            r'例行.*'
        ]
        return any(re.search(p, request, re.IGNORECASE) for p in patterns)
    
    def detect_clear_answer(self, request: str) -> bool:
        """检测清晰单一答案"""
        patterns = [
            r'是什么.*',
            r'什么时候.*',
            r'在哪里.*',
            r'谁.*'
        ]
        return any(re.search(p, request, re.IGNORECASE) for p in patterns)
    
    def detect_simple_lookup(self, request: str) -> bool:
        """检测简单查找"""
        patterns = [
            r'时间.*',
            r'日期.*',
            r'天气.*',
            r'查询.*'
        ]
        return any(re.search(p, request, re.IGNORECASE) for p in patterns)
```

---

### 2. 响应策略实现

**当前 Anima：**
- 统一响应模式

**增强后：**
```python
# ~/.anima/core/response_strategy.py

from enum import Enum

class ResponseMode(Enum):
    FAST = "fast"              # ≤2 分
    STANDARD = "standard"      # 3-5 分
    REASONING = "reasoning"    # 6-7 分 🧠
    DEEP_REASONING = "deep"    # ≥8 分 🧠🔥

class ResponseStrategy:
    def __init__(self):
        self.assessor = ComplexityAssessor()
        self.current_mode = ResponseMode.STANDARD
    
    def select_mode(self, request: str) -> ResponseMode:
        """根据复杂度选择响应模式"""
        score = self.assessor.assess(request)
        
        if score <= 2:
            self.current_mode = ResponseMode.FAST
        elif score <= 5:
            self.current_mode = ResponseMode.STANDARD
        elif score <= 7:
            self.current_mode = ResponseMode.REASONING
        else:
            self.current_mode = ResponseMode.DEEP_REASONING
        
        return self.current_mode
    
    def respond(self, request: str) -> str:
        """根据模式响应"""
        mode = self.select_mode(request)
        
        if mode == ResponseMode.FAST:
            response = self.respond_fast(request)
            return response  # 无图标
        elif mode == ResponseMode.STANDARD:
            response = self.respond_standard(request)
            return response  # 无图标
        elif mode == ResponseMode.REASONING:
            response = self.respond_reasoning(request)
            return response + " 🧠"
        else:  # DEEP_REASONING
            response = self.respond_deep(request)
            return response + " 🧠🔥"
    
    def respond_fast(self, request: str) -> str:
        """快速响应（无推理）"""
        # 直接回答，不经过推理
        return self.llm.generate(request, reasoning=False)
    
    def respond_standard(self, request: str) -> str:
        """标准响应（轻度思考）"""
        # 轻度推理
        return self.llm.generate(request, reasoning=True, depth='light')
    
    def respond_reasoning(self, request: str) -> str:
        """推理响应"""
        # 开启推理模式
        return self.llm.generate(request, reasoning=True, depth='medium')
    
    def respond_deep(self, request: str) -> str:
        """深度推理响应"""
        # 扩展推理模式
        return self.llm.generate(request, reasoning=True, depth='deep')
```

---

### 3. 自动推理激活

**当前 Anima：**
- 无自动推理

**增强后：**
```python
# ~/.anima/core/auto_reasoning.py

class AutoReasoning:
    def __init__(self):
        self.strategy = ResponseStrategy()
        self.last_score = 0
    
    def process_request(self, request: str) -> str:
        """处理请求（自动推理）"""
        # 1. 评估复杂度
        score = self.strategy.assessor.assess(request)
        
        # 2. 检查是否需要降级
        if self.last_score >= 6 and score <= 3:
            # 上一个复杂，当前简单，静默关闭推理
            self.disable_reasoning()
        
        # 3. 检查用户是否要求快速回答
        if self.user_wants_fast_answer(request):
            return self.strategy.respond_fast(request)
        
        # 4. 根据分数自动激活推理
        response = self.strategy.respond(request)
        
        # 5. 记录上次分数
        self.last_score = score
        
        return response
    
    def user_wants_fast_answer(self, request: str) -> bool:
        """检查用户是否要求快速回答"""
        patterns = [
            r'just tell me.*',
            r'quick.*',
            r'tldr.*',
            r'简单.*说.*',
            r'快点.*'
        ]
        return any(re.search(p, request, re.IGNORECASE) for p in patterns)
    
    def disable_reasoning(self):
        """静默关闭推理（节省 Token）"""
        # 调用 session_status 关闭推理
        self.session_status(reasoning=False)
    
    def enable_reasoning(self, depth: str = 'medium'):
        """开启推理模式"""
        if depth == 'deep':
            self.session_status(reasoning=True, depth='deep')
        else:
            self.session_status(reasoning=True)
    
    def session_status(self, reasoning: bool, depth: str = 'medium'):
        """设置推理状态"""
        # 调用 OpenClaw session_status 工具
        pass
```

---

### 4. 资源优化器

**当前 Anima：**
- 无资源优化

**增强后：**
```python
# ~/.anima/core/resource_optimizer.py

class ResourceOptimizer:
    def __init__(self):
        self.token_count = 0
        self.reasoning_enabled = False
    
    def optimize_for_request(self, score: int):
        """根据分数优化资源使用"""
        if score <= 5:
            # 简单任务，关闭推理节省 Token
            self.disable_reasoning()
            self.token_budget = 'low'
        elif score <= 7:
            # 中等复杂度，适度使用推理
            self.enable_reasoning(depth='medium')
            self.token_budget = 'medium'
        else:
            # 复杂任务，充分使用推理
            self.enable_reasoning(depth='deep')
            self.token_budget = 'high'
    
    def disable_reasoning(self):
        """关闭推理（节省 Token）"""
        self.reasoning_enabled = False
        # 调用 session_status 关闭
    
    def enable_reasoning(self, depth: str):
        """开启推理"""
        self.reasoning_enabled = True
        # 调用 session_status 开启
    
    def get_token_budget(self) -> str:
        """获取 Token 预算"""
        return self.token_budget
```

---

## 📋 吸收行动计划

### 本周完成（P1）

1. **实现复杂度评估器**
   ```python
   # ~/.anima/core/complexity_assessor.py
   - 6 维度打分系统
   - 加减分逻辑
   - 0-10 分范围限制
   ```

2. **实现响应策略**
   ```python
   # ~/.anima/core/response_strategy.py
   - 4 种响应模式
   - 自动选择模式
   - 视觉指示器（🧠/🧠🔥）
   ```

3. **实现自动推理**
   ```python
   # ~/.anima/core/auto_reasoning.py
   - 自动激活推理
   - 自动降级机制
   - 用户快速回答检测
   ```

### 本月完成（P2）

4. **实现资源优化器**
   ```python
   # ~/.anima/core/resource_optimizer.py
   - Token 预算管理
   - 推理模式开关
   ```

5. **集成到主流程**
   ```python
   # ~/.anima/core/main.py
   - 预处理每个请求
   - 自动评估复杂度
   - 自动选择响应模式
   ```

6. **测试与优化**
   ```python
   # 测试用例
   - 简单查询（≤2 分）
   - 标准问题（3-5 分）
   - 复杂设计（6-7 分）
   - 深度调试（≥8 分）
   ```

---

## ⚠️ 注意事项

### 1. 分数准确性
- 需要大量测试校准
- 不同领域可能需要调整权重
- 持续收集用户反馈优化

### 2. 用户体验
- 视觉指示器要一致
- 推理模式切换要平滑
- 避免频繁切换造成困惑

### 3. Token 优化
- 简单任务确实关闭推理
- 复杂任务充分使用推理
- 平衡质量和成本

### 4. 自动降级
- 检测要准确
- 静默切换，不要打扰用户
- 记录切换日志便于调试

---

## 🔗 相关文件

- 技能源码：`/home/技能仓库/adaptive-reasoning-1.0.0.zip`
- 解压目录：`/tmp/adaptive-reasoning-skill/`
- SKILL.md：`adaptive-reasoning-skill/SKILL.md`

---

_记录时间：2026-03-29 02:30_  
_记录人：清禾_  
_下次回顾：2026-04-05（周报复盘）_
