# Anima AIOS v6.3.0 详细设计方案

**版本：** v6.3.0  
**主题：** 学习成长 - 从被动执行到主动成长  
**日期：** 2026-03-29  
**负责人：** 清禾

---

## 📋 一、需求分析

### 1.1 背景

Anima AIOS v6.2.4 已完成 Hook 系统基础设施。v6.3.0 将建立学习成长系统，实现从被动执行到主动成长的跨越。

### 1.2 问题陈述

**当前问题：**
- Anima 缺乏主动学习能力，需要人工触发
- 没有任务复杂度评估，复杂任务用简单策略处理
- 没有自反思机制，无法从错误中学习
- 没有进化策略，无法适应不同场景
- 没有任务队列，依赖人类消息驱动

**用户需求：**
- 能够主动识别学习信号并自动学习
- 能够根据任务复杂度自动选择推理策略
- 能够从错误中自反思并改进
- 能够有多种进化策略适应不同场景
- 能够有任务队列实现持续工作

### 1.3 解决方案

**核心方案：**
1. **学习信号系统** - 自动检测和触发学习行为
2. **自反思引擎** - 任务后自动评估和改进
3. **进化策略系统** - 多种策略适应不同场景
4. **技能蒸馏系统** - 从成功案例提取通用能力
5. **复杂度评估系统** - 智能判断任务复杂度并选择策略
6. **任务队列系统** - 实现持续工作和主动服务

---

## 🏗️ 二、系统架构

### 2.1 整体架构

```
┌─────────────────────────────────────────────────────────────────┐
│                     Anima AIOS v6.3.0                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │              Learning Growth System                       │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐   │  │
│  │  │ Learning    │  │ Self       │  │ Evolution   │   │  │
│  │  │ Signals     │→ │ Reflection  │→ │ Strategies  │   │  │
│  │  │ Detector    │  │ Engine     │  │             │   │  │
│  │  └─────────────┘  └─────────────┘  └─────────────┘   │  │
│  │         ↓               ↓               ↓              │  │
│  │  ┌─────────────────────────────────────────────────┐   │  │
│  │  │           Skill Distiller                        │   │  │
│  │  │   (Extract common abilities from success)        │   │  │
│  │  └─────────────────────────────────────────────────┘   │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │              Complexity Assessment System                 │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐   │  │
│  │  │ 6-Dimension │→ │ Complexity  │→ │ Auto        │   │  │
│  │  │ Assessment  │  │ Score       │  │ Reasoning   │   │  │
│  │  └─────────────┘  └─────────────┘  │ Activator   │   │  │
│  │                                      └─────────────┘   │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │              Proactive Work System                       │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐   │  │
│  │  │ Task        │→ │ Proactive   │→ │ Active      │   │  │
│  │  │ Queue       │  │ Heartbeat   │  │ Service     │   │  │
│  │  └─────────────┘  └─────────────┘  └─────────────┘   │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │              Hook System (v6.2.4)                      │  │
│  │  PRE_EXECUTE → POST_EXECUTE → ON_ERROR                 │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 2.2 学习信号系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                 Learning Signals Detector                    │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Input Sources:                                             │
│  ├── User Corrections (纠正)                               │
│  ├── User Preferences (偏好)                               │
│  ├── Error Occurrences (错误)                               │
│  ├── Success Patterns (成功模式)                           │
│  └── Task Outcomes (任务结果)                              │
│                                                             │
│  Signal Types:                                              │
│  ├── CORRECTION - 纠正信号                                 │
│  ├── PREFERENCE - 偏好信号                                  │
│  ├── ERROR - 错误信号                                      │
│  ├── SUCCESS - 成功信号                                    │
│  └── KNOWLEDGE_GAP - 知识缺口信号                          │
│                                                             │
│  Detection Methods:                                          │
│  ├── Pattern Matching (模式匹配)                            │
│  ├── Frequency Analysis (频率分析)                          │
│  ├── Confidence Scoring (置信度评分)                        │
│  └── Temporal Correlation (时间关联)                         │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 2.3 进化策略系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                  Evolution Strategies                        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  7 Evolution Strategies:                                    │
│                                                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐       │
│  │  BALANCED   │  │  INNOVATE  │  │  HARDEN     │       │
│  │  平衡策略   │  │  创新策略   │  │  加固策略   │       │
│  │  稳定改进   │  │  探索新方法 │  │  防止退化   │       │
│  └─────────────┘  └─────────────┘  └─────────────┘       │
│                                                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐       │
│  │  REPAIR     │  │  SPECIALIZE │  │  GENERALIZE │       │
│  │  修复策略   │  │  专精策略   │  │  泛化策略   │       │
│  │  修复失败   │  │  深耕细分   │  │  扩大范围   │       │
│  └─────────────┘  └─────────────┘  └─────────────┘       │
│                                                             │
│  ┌─────────────┐                                           │
│  │  RESTART    │                                           │
│  │  重启策略   │                                           │
│  │  重新开始   │                                           │
│  └─────────────┘                                           │
│                                                             │
│  Strategy Selection:                                         │
│  ├── Context Analysis                                       │
│  ├── Historical Performance                                 │
│  └── Current Goals                                          │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 📐 三、详细设计

### 3.1 Learning Signals Detector

```python
# ~/.anima/core/learning_signals.py

from enum import Enum
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Callable
from datetime import datetime
from pathlib import Path
import re

class LearningSignalType(Enum):
    """学习信号类型"""
    CORRECTION = "correction"           # 纠正信号
    PREFERENCE = "preference"           # 偏好信号
    ERROR = "error"                     # 错误信号
    SUCCESS = "success"                 # 成功信号
    KNOWLEDGE_GAP = "knowledge_gap"    # 知识缺口信号

class Confidence(Enum):
    """置信度"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"

@dataclass
class LearningSignal:
    """学习信号"""
    id: str
    signal_type: LearningSignalType
    confidence: Confidence
    source: str                           # 来源：user, system, pattern
    content: str                           # 信号内容
    context: Dict                          # 上下文信息
    suggested_action: Optional[str] = None  # 建议动作
    created_at: datetime = field(default_factory=datetime.now)
    processed: bool = False               # 是否已处理

class LearningSignalsDetector:
    """
    学习信号检测器
    
    从用户反馈、系统事件、任务结果中检测学习信号。
    """
    
    # 信号模式
    CORRECTION_PATTERNS = [
        r"纠正[:：]\s*(.+)",
        r"不对[:：]\s*(.+)",
        r"应该[:：]\s*(.+)",
        r"正确的是[:：]\s*(.+)",
        r"❌(.+)",
    ]
    
    PREFERENCE_PATTERNS = [
        r"更喜欢[:：]\s*(.+)",
        r"偏好[:：]\s*(.+)",
        r"通常[:：]\s*(.+)",
        r"一般会[:：]\s*(.+)",
        r"👍(.+)",
    ]
    
    ERROR_PATTERNS = [
        r"错误[:：]\s*(.+)",
        r"失败[:：]\s*(.+)",
        r"不对[:：]\s*(.+)",
        r"Bug[:：]\s*(.+)",
        r"❌(.+)",
    ]
    
    SUCCESS_PATTERNS = [
        r"对了[:：]\s*(.+)",
        r"正确[:：]\s*(.+)",
        r"成功[:：]\s*(.+)",
        r"很好[:：]\s*(.+)",
        r"✅(.+)",
        r"👍(.+)",
    ]
    
    def __init__(self):
        self.signals: List[LearningSignal] = []
        self.signal_history: List[LearningSignal] = []
        self._compile_patterns()
    
    def _compile_patterns(self):
        """编译正则表达式"""
        self.correction_regex = [re.compile(p, re.M) for p in self.CORRECTION_PATTERNS]
        self.preference_regex = [re.compile(p, re.M) for p in self.PREFERENCE_PATTERNS]
        self.error_regex = [re.compile(p, re.M) for p in self.ERROR_PATTERNS]
        self.success_regex = [re.compile(p, re.M) for p in self.SUCCESS_PATTERNS]
    
    def detect_from_feedback(self, feedback: str, source: str = "user") -> List[LearningSignal]:
        """
        从反馈中检测学习信号
        
        Args:
            feedback: 用户反馈内容
            source: 来源（user/system/pattern）
            
        Returns:
            检测到的学习信号列表
        """
        signals = []
        
        # 检测纠正信号
        signals.extend(self._detect_corrections(feedback, source))
        
        # 检测偏好信号
        signals.extend(self._detect_preferences(feedback, source))
        
        # 检测错误信号
        signals.extend(self._detect_errors(feedback, source))
        
        # 检测成功信号
        signals.extend(self._detect_successes(feedback, source))
        
        # 添加到历史
        self.signal_history.extend(signals)
        
        return signals
    
    def _detect_corrections(self, text: str, source: str) -> List[LearningSignal]:
        """检测纠正信号"""
        signals = []
        
        for pattern in self.correction_regex:
            matches = pattern.findall(text)
            for match in matches:
                signal = LearningSignal(
                    id=self._generate_id(),
                    signal_type=LearningSignalType.CORRECTION,
                    confidence=self._assess_confidence(text, match),
                    source=source,
                    content=match.strip() if isinstance(match, str) else match[0].strip(),
                    context={"original_text": text}
                )
                signals.append(signal)
                self.signals.append(signal)
        
        return signals
    
    def _detect_preferences(self, text: str, source: str) -> List[LearningSignal]:
        """检测偏好信号"""
        signals = []
        
        for pattern in self.preference_regex:
            matches = pattern.findall(text)
            for match in matches:
                signal = LearningSignal(
                    id=self._generate_id(),
                    signal_type=LearningSignalType.PREFERENCE,
                    confidence=self._assess_confidence(text, match),
                    source=source,
                    content=match.strip() if isinstance(match, str) else match[0].strip(),
                    context={"original_text": text}
                )
                signals.append(signal)
                self.signals.append(signal)
        
        return signals
    
    def _detect_errors(self, text: str, source: str) -> List[LearningSignal]:
        """检测错误信号"""
        signals = []
        
        for pattern in self.error_regex:
            matches = pattern.findall(text)
            for match in matches:
                signal = LearningSignal(
                    id=self._generate_id(),
                    signal_type=LearningSignalType.ERROR,
                    confidence=self._assess_confidence(text, match),
                    source=source,
                    content=match.strip() if isinstance(match, str) else match[0].strip(),
                    context={"original_text": text}
                )
                signals.append(signal)
                self.signals.append(signal)
        
        return signals
    
    def _detect_successes(self, text: str, source: str) -> List[LearningSignal]:
        """检测成功信号"""
        signals = []
        
        for pattern in self.success_regex:
            matches = pattern.findall(text)
            for match in matches:
                signal = LearningSignal(
                    id=self._generate_id(),
                    signal_type=LearningSignalType.SUCCESS,
                    confidence=self._assess_confidence(text, match),
                    source=source,
                    content=match.strip() if isinstance(match, str) else match[0].strip(),
                    context={"original_text": text}
                )
                signals.append(signal)
                self.signals.append(signal)
        
        return signals
    
    def _assess_confidence(self, text: str, match: str) -> Confidence:
        """评估置信度"""
        match_str = match.strip() if isinstance(match, str) else match[0].strip()
        
        # 高置信度：明确的纠正/偏好词
        high_confidence_indicators = ["纠正", "不对", "应该", "更喜欢", "偏好", "错误", "成功"]
        for indicator in high_confidence_indicators:
            if indicator in text:
                return Confidence.HIGH
        
        # 中置信度：有明确标记
        medium_confidence_indicators = ["❌", "✅", "👍", "通常", "一般"]
        for indicator in medium_confidence_indicators:
            if indicator in text:
                return Confidence.MEDIUM
        
        return Confidence.LOW
    
    def _generate_id(self) -> str:
        """生成唯一 ID"""
        import uuid
        return str(uuid.uuid4())
    
    def get_unprocessed_signals(self) -> List[LearningSignal]:
        """获取未处理的学习信号"""
        return [s for s in self.signals if not s.processed]
    
    def mark_processed(self, signal_id: str):
        """标记信号已处理"""
        for signal in self.signals:
            if signal.id == signal_id:
                signal.processed = True
                break
    
    def get_signals_by_type(self, signal_type: LearningSignalType) -> List[LearningSignal]:
        """按类型获取信号"""
        return [s for s in self.signals if s.signal_type == signal_type]
```

### 3.2 Self Reflection Engine

```python
# ~/.anima/core/self_reflection.py

from enum import Enum
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime

class ReflectionQuestion(Enum):
    """自反思问题"""
    WHAT_HAPPENED = "what_happened"           # 发生了什么？
    WHAT_WENT_WELL = "what_went_well"         # 什么做得好？
    WHAT_COULD_BE_BETTER = "what_could_be_better"  # 什么可以改进？
    WHAT_LEARNED = "what_learned"             # 学到了什么？
    WHAT_WILL_CHANGE = "what_will_change"      # 会改变什么？

@dataclass
class ReflectionResult:
    """反思结果"""
    task_id: str
    questions: Dict[ReflectionQuestion, str]  # 问题 → 回答
    overall_score: float                      # 0-10
    key_insights: List[str]
    improvement_actions: List[str]
    created_at: datetime = field(default_factory=datetime.now)

class SelfReflectionEngine:
    """
    自反思引擎
    
    任务完成后自动进行 3 问题评估。
    """
    
    # 标准反思问题
    STANDARD_QUESTIONS = [
        ReflectionQuestion.WHAT_HAPPENED,
        ReflectionQuestion.WHAT_WENT_WELL,
        ReflectionQuestion.WHAT_COULD_BE_BETTER,
    ]
    
    # 深度反思问题（用于重要任务）
    DEEP_QUESTIONS = [
        ReflectionQuestion.WHAT_HAPPENED,
        ReflectionQuestion.WHAT_WENT_WELL,
        ReflectionQuestion.WHAT_COULD_BE_BETTER,
        ReflectionQuestion.WHAT_LEARNED,
        ReflectionQuestion.WHILL_CHANGE,
    ]
    
    def __init__(self):
        self.reflection_history: List[ReflectionResult] = []
        self.question_templates = self._load_question_templates()
    
    def _load_question_templates(self) -> Dict[ReflectionQuestion, str]:
        """加载问题模板"""
        return {
            ReflectionQuestion.WHAT_HAPPENED: "描述任务执行过程：{task_context}",
            ReflectionQuestion.WHAT_WENT_WELL: "列出任务中做得好的 3 个方面：",
            ReflectionQuestion.WHAT_COULD_BE_BETTER: "列出任务中需要改进的 3 个方面：",
            ReflectionQuestion.WHAT_LEARNED: "从这次任务中学到了什么？",
            ReflectionQuestion.WHAT_WILL_CHANGE: "基于这次经验，你将做出什么改变？",
        }
    
    async def reflect(
        self,
        task_id: str,
        task_context: Dict,
        task_result: Dict,
        questions: Optional[List[ReflectionQuestion]] = None
    ) -> ReflectionResult:
        """
        执行自反思
        
        Args:
            task_id: 任务 ID
            task_context: 任务上下文
            task_result: 任务结果
            questions: 自定义问题列表（默认使用标准问题）
            
        Returns:
            反思结果
        """
        questions = questions or self.STANDARD_QUESTIONS
        
        # 生成问题
        question_answers = {}
        for question in questions:
            template = self.question_templates.get(question, "")
            question_text = template.format(**task_context)
            question_answers[question] = question_text
        
        # 计算总体评分
        overall_score = self._calculate_score(task_result)
        
        # 提取关键洞察
        key_insights = self._extract_insights(task_context, task_result)
        
        # 提取改进动作
        improvement_actions = self._extract_actions(task_result)
        
        result = ReflectionResult(
            task_id=task_id,
            questions=question_answers,
            overall_score=overall_score,
            key_insights=key_insights,
            improvement_actions=improvement_actions
        )
        
        # 保存历史
        self.reflection_history.append(result)
        
        return result
    
    def _calculate_score(self, task_result: Dict) -> float:
        """计算总体评分"""
        # 基于任务结果计算评分
        success = task_result.get("success", True)
        error = task_result.get("error", None)
        efficiency = task_result.get("efficiency", 1.0)
        
        if not success:
            return 3.0
        
        base_score = 7.0
        efficiency_bonus = (efficiency - 1.0) * 2.0  # 效率加成
        
        return min(10.0, max(0.0, base_score + efficiency_bonus))
    
    def _extract_insights(self, context: Dict, result: Dict) -> List[str]:
        """提取关键洞察"""
        insights = []
        
        # 从上下文中提取洞察
        if context.get("complexity") == "high":
            insights.append("高复杂度任务需要更多推理步骤")
        
        if context.get("domain"):
            insights.append(f"领域 {context['domain']} 有特定的最佳实践")
        
        # 从结果中提取洞察
        if result.get("patterns_detected"):
            insights.extend(result["patterns_detected"])
        
        return insights[:5]  # 最多 5 个洞察
    
    def _extract_actions(self, result: Dict) -> List[str]:
        """提取改进动作"""
        actions = []
        
        if not result.get("success", True):
            actions.append("分析失败原因并记录到学习日志")
        
        if result.get("inefficiencies"):
            actions.append(f"优化: {result['inefficiencies'][0]}")
        
        if result.get("missing_knowledge"):
            actions.append(f"补充知识: {result['missing_knowledge'][0]}")
        
        return actions[:3]  # 最多 3 个动作
    
    def get_recent_reflections(self, limit: int = 10) -> List[ReflectionResult]:
        """获取最近的反思结果"""
        return self.reflection_history[-limit:]
    
    def get_improvement_trends(self) -> Dict:
        """获取改进趋势"""
        if not self.reflection_history:
            return {"trend": "no_data"}
        
        scores = [r.overall_score for r in self.reflection_history[-10:]]
        avg_score = sum(scores) / len(scores)
        
        if len(scores) >= 2:
            trend = "improving" if scores[-1] > scores[0] else "declining"
        else:
            trend = "stable"
        
        return {
            "trend": trend,
            "average_score": avg_score,
            "recent_scores": scores
        }
```

### 3.3 Evolution Strategy Engine

```python
# ~/.anima/core/evolution_strategy.py

from enum import Enum
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Callable
from datetime import datetime

class EvolutionStrategy(Enum):
    """进化策略"""
    BALANCED = "balanced"           # 平衡策略：稳定改进
    INNOVATE = "innovate"           # 创新策略：探索新方法
    HARDEN = "harden"               # 加固策略：防止退化
    REPAIR = "repair"               # 修复策略：修复失败
    SPECIALIZE = "specialize"       # 专精策略：深耕细分领域
    GENERALIZE = "generalize"       # 泛化策略：扩大应用范围
    RESTART = "restart"            # 重启策略：重新开始

@dataclass
class EvolutionConfig:
    """进化配置"""
    strategy: EvolutionStrategy
    intensity: float = 0.5           # 0-1，策略执行强度
    focus_areas: List[str] = field(default_factory=list)  # 重点领域
    constraints: Dict = field(default_factory=dict)      # 约束条件

class EvolutionStrategyEngine:
    """
    进化策略引擎
    
    根据上下文选择合适的进化策略。
    """
    
    def __init__(self):
        self.current_strategy = EvolutionStrategy.BALANCED
        self.strategy_history: List[EvolutionConfig] = []
        self.performance_tracker = StrategyPerformanceTracker()
    
    def select_strategy(self, context: Dict) -> EvolutionConfig:
        """
        选择进化策略
        
        Args:
            context: 上下文信息，包含：
                - recent_performance: 最近表现
                - task_type: 任务类型
                - error_rate: 错误率
                - goal: 当前目标
                
        Returns:
            选定的进化配置
        """
        recent_perf = context.get("recent_performance", [])
        error_rate = context.get("error_rate", 0.0)
        task_complexity = context.get("task_complexity", "medium")
        
        # 基于错误率选择
        if error_rate > 0.3:
            strategy = EvolutionStrategy.REPAIR
        elif error_rate > 0.15:
            strategy = EvolutionStrategy.HARDEN
        # 基于任务复杂度选择
        elif task_complexity == "high":
            strategy = EvolutionStrategy.SPECIALIZE
        elif task_complexity == "low":
            strategy = EvolutionStrategy.GENERALIZE
        # 基于最近表现选择
        elif self._is_performance_declining(recent_perf):
            strategy = EvolutionStrategy.REPAIR
        elif self._is_performance_stable(recent_perf):
            strategy = EvolutionStrategy.INNOVATE
        else:
            strategy = EvolutionStrategy.BALANCED
        
        # 创建配置
        config = EvolutionConfig(
            strategy=strategy,
            intensity=self._calculate_intensity(strategy, context),
            focus_areas=self._identify_focus_areas(context),
            constraints=self._get_constraints(strategy)
        )
        
        self.current_strategy = strategy
        self.strategy_history.append(config)
        
        return config
    
    def _is_performance_declining(self, recent_perf: List[float]) -> bool:
        """判断表现是否下降"""
        if len(recent_perf) < 3:
            return False
        return recent_perf[-1] < recent_perf[-3]
    
    def _is_performance_stable(self, recent_perf: List[float]) -> bool:
        """判断表现是否稳定"""
        if len(recent_perf) < 3:
            return True
        variance = sum((x - sum(recent_perf)/len(recent_perf))**2 for x in recent_perf) / len(recent_perf)
        return variance < 0.1
    
    def _calculate_intensity(self, strategy: EvolutionStrategy, context: Dict) -> float:
        """计算策略执行强度"""
        base_intensity = 0.5
        
        if strategy == EvolutionStrategy.HARDEN:
            return 0.8  # 高强度加固
        elif strategy == EvolutionStrategy.REPAIR:
            return 0.7  # 中高强度修复
        elif strategy == EvolutionStrategy.INNOVATE:
            return 0.6  # 中等强度创新
        elif strategy == EvolutionStrategy.RESTART:
            return 1.0  # 全力重启
        
        return base_intensity
    
    def _identify_focus_areas(self, context: Dict) -> List[str]:
        """识别重点领域"""
        focus_areas = []
        
        if context.get("error_rate", 0) > 0.1:
            focus_areas.append("error_reduction")
        
        if context.get("task_complexity") == "high":
            focus_areas.append("complex_task_handling")
        
        if context.get("efficiency") < 0.8:
            focus_areas.append("efficiency_improvement")
        
        return focus_areas
    
    def _get_constraints(self, strategy: EvolutionStrategy) -> Dict:
        """获取策略约束"""
        constraints = {
            "max_changes": 3,
            "preserve_core_behavior": True
        }
        
        if strategy == EvolutionStrategy.HARDEN:
            constraints["preserve_all"] = True
            constraints["max_changes"] = 1
        
        return constraints
    
    def apply_strategy(
        self,
        config: EvolutionConfig,
        learning_data: List[Dict]
    ) -> List[Dict]:
        """
        应用进化策略
        
        Args:
            config: 进化配置
            learning_data: 学习数据
            
        Returns:
            应用后的建议变更
        """
        if config.strategy == EvolutionStrategy.BALANCED:
            return self._apply_balanced(learning_data, config.intensity)
        elif config.strategy == EvolutionStrategy.INNOVATE:
            return self._apply_innovate(learning_data, config.intensity)
        elif config.strategy == EvolutionStrategy.HARDEN:
            return self._apply_harden(learning_data, config.intensity)
        elif config.strategy == EvolutionStrategy.REPAIR:
            return self._apply_repair(learning_data, config.intensity)
        elif config.strategy == EvolutionStrategy.SPECIALIZE:
            return self._apply_specialize(learning_data, config.intensity)
        elif config.strategy == EvolutionStrategy.GENERALIZE:
            return self._apply_generalize(learning_data, config.intensity)
        elif config.strategy == EvolutionStrategy.RESTART:
            return self._apply_restart(learning_data)
        
        return []
    
    def _apply_balanced(self, data: List[Dict], intensity: float) -> List[Dict]:
        """应用平衡策略"""
        suggestions = []
        for item in data:
            if item.get("confidence", 0) > 0.7:
                suggestions.append({
                    "action": "adopt",
                    "item": item,
                    "priority": "high" if intensity > 0.6 else "medium"
                })
        return suggestions
    
    def _apply_innovate(self, data: List[Dict], intensity: float) -> List[Dict]:
        """应用创新策略"""
        suggestions = []
        for item in data:
            if item.get("novelty", 0) > 0.5:
                suggestions.append({
                    "action": "experiment",
                    "item": item,
                    "priority": "high"
                })
        return suggestions
    
    def _apply_harden(self, data: List[Dict], intensity: float) -> List[Dict]:
        """应用加固策略"""
        suggestions = []
        for item in data:
            if item.get("failure_count", 0) > 0:
                suggestions.append({
                    "action": "fix",
                    "item": item,
                    "priority": "critical"
                })
        return suggestions
    
    def _apply_repair(self, data: List[Dict], intensity: float) -> List[Dict]:
        """应用修复策略"""
        suggestions = []
        for item in data:
            if item.get("recent_failure", False):
                suggestions.append({
                    "action": "repair",
                    "item": item,
                    "priority": "critical"
                })
        return suggestions
    
    def _apply_specialize(self, data: List[Dict], intensity: float) -> List[Dict]:
        """应用专精策略"""
        suggestions = []
        for item in data:
            if item.get("domain_expertise", 0) > 0.6:
                suggestions.append({
                    "action": "deepen",
                    "item": item,
                    "priority": "high"
                })
        return suggestions
    
    def _apply_generalize(self, data: List[Dict], intensity: float) -> List[Dict]:
        """应用泛化策略"""
        suggestions = []
        for item in data:
            if item.get("specific_to_general", False):
                suggestions.append({
                    "action": "generalize",
                    "item": item,
                    "priority": "medium"
                })
        return suggestions
    
    def _apply_restart(self, data: List[Dict]) -> List[Dict]:
        """应用重启策略"""
        return [{"action": "reset", "item": None, "priority": "critical"}]


class StrategyPerformanceTracker:
    """策略表现追踪器"""
    
    def __init__(self):
        self.performance_data: Dict[EvolutionStrategy, List[float]] = {
            s: [] for s in EvolutionStrategy
        }
    
    def record(self, strategy: EvolutionStrategy, performance: float):
        """记录策略表现"""
        self.performance_data[strategy].append(performance)
        
        # 只保留最近 20 条记录
        if len(self.performance_data[strategy]) > 20:
            self.performance_data[strategy] = self.performance_data[strategy][-20:]
    
    def get_best_strategy(self) -> EvolutionStrategy:
        """获取最佳策略"""
        best_strategy = EvolutionStrategy.BALANCED
        best_avg = 0.0
        
        for strategy, performances in self.performance_data.items():
            if performances:
                avg = sum(performances) / len(performances)
                if avg > best_avg:
                    best_avg = avg
                    best_strategy = strategy
        
        return best_strategy
```

### 3.4 Complexity Assessor

```python
# ~/.anima/core/complexity_assessor.py

from enum import Enum
from dataclasses import dataclass
from typing import Dict, List

class ComplexityLevel(Enum):
    """复杂度等级"""
    TRIVIAL = "trivial"       # trivial: 简单问答
    LOW = "low"              # low: 简单任务
    MEDIUM = "medium"        # medium: 标准任务
    HIGH = "high"            # high: 复杂任务
    VERY_HIGH = "very_high"  # very_high: 极复杂任务

class ComplexityScore:
    """复杂度评分"""
    
    def __init__(self):
        self.total_score: float = 0.0
        self.dimensions: Dict[str, float] = {}
        self.level: ComplexityLevel = ComplexityLevel.MEDIUM
        self.reasoning_recommended: bool = False
        self.reasoning_type: str = "standard"  # standard, chain_of_thought, tree_of_thought

class ComplexityAssessor:
    """
    复杂度评估器
    
    6 维度评估任务复杂度：
    1. 任务长度 (Task Length)
    2. 领域多样性 (Domain Diversity)
    3. 推理深度 (Reasoning Depth)
    4. 不确定性 (Uncertainty)
    5. 上下文依赖 (Context Dependency)
    6. 输出约束 (Output Constraints)
    """
    
    # 维度权重
    DIMENSION_WEIGHTS = {
        "task_length": 0.15,
        "domain_diversity": 0.15,
        "reasoning_depth": 0.25,
        "uncertainty": 0.20,
        "context_dependency": 0.15,
        "output_constraints": 0.10
    }
    
    # 复杂度阈值
    COMPLEXITY_THRESHOLDS = {
        ComplexityLevel.TRIVIAL: (0, 2.0),
        ComplexityLevel.LOW: (2.0, 3.5),
        ComplexityLevel.MEDIUM: (3.5, 5.5),
        ComplexityLevel.HIGH: (5.5, 7.5),
        ComplexityLevel.VERY_HIGH: (7.5, 10.0)
    }
    
    # 推理类型阈值
    REASONING_THRESHOLDS = {
        "none": (0, 2.5),           # 不需要推理
        "standard": (2.5, 4.5),       # 标准推理
        "chain_of_thought": (4.5, 6.5), # 思维链
        "tree_of_thought": (6.5, 10.0) # 思维树
    }
    
    def assess(self, task: str, context: Dict) -> ComplexityScore:
        """
        评估任务复杂度
        
        Args:
            task: 任务描述
            context: 上下文信息
                - conversation_history: 对话历史
                - domain_knowledge: 领域知识
                - user_preferences: 用户偏好
                
        Returns:
            复杂度评分
        """
        score = ComplexityScore()
        
        # 评估各维度
        score.dimensions["task_length"] = self._assess_task_length(task)
        score.dimensions["domain_diversity"] = self._assess_domain_diversity(task, context)
        score.dimensions["reasoning_depth"] = self._assess_reasoning_depth(task)
        score.dimensions["uncertainty"] = self._assess_uncertainty(task, context)
        score.dimensions["context_dependency"] = self._assess_context_dependency(task, context)
        score.dimensions["output_constraints"] = self._assess_output_constraints(task)
        
        # 计算总分
        score.total_score = sum(
            score.dimensions[dim] * weight
            for dim, weight in self.DIMENSION_WEIGHTS.items()
        )
        
        # 确定复杂度等级
        score.level = self._determine_level(score.total_score)
        
        # 确定是否需要推理
        score.reasoning_recommended = score.dimensions["reasoning_depth"] > 3.0
        score.reasoning_type = self._determine_reasoning_type(score.dimensions["reasoning_depth"])
        
        return score
    
    def _assess_task_length(self, task: str) -> float:
        """评估任务长度"""
        words = len(task.split())
        
        if words < 10:
            return 1.0  # 极短
        elif words < 50:
            return 2.0  # 短
        elif words < 200:
            return 4.0  # 中等
        elif words < 500:
            return 6.0  # 长
        else:
            return 8.0  # 极长
    
    def _assess_domain_diversity(self, task: str, context: Dict) -> float:
        """评估领域多样性"""
        # 检测领域切换
        domains = context.get("detected_domains", [])
        diversity = len(set(domains)) if domains else 1
        
        # 基于任务关键词判断
        multi_domain_indicators = ["和", "与", "以及", "同时"]
        has_multiple = any(ind in task for ind in multi_domain_indicators)
        
        if has_multiple:
            diversity += 1
        
        # 评分
        if diversity >= 3:
            return 7.0
        elif diversity == 2:
            return 5.0
        else:
            return 3.0
    
    def _assess_reasoning_depth(self, task: str) -> float:
        """评估推理深度"""
        score = 3.0  # 默认中等
        
        # 推理关键词
        reasoning_keywords = {
            # 简单推理
            "因为": 0.5, "所以": 0.5, "如果": 0.5,
            # 中等推理
            "分析": 1.0, "比较": 1.0, "推理": 1.0,
            # 复杂推理
            "证明": 1.5, "推导": 1.5, "论证": 1.5,
            # 极复杂推理
            "创造": 2.0, "设计": 2.0, "发明": 2.0
        }
        
        for keyword, delta in reasoning_keywords.items():
            if keyword in task:
                score += delta
        
        return min(10.0, max(0.0, score))
    
    def _assess_uncertainty(self, task: str, context: Dict) -> float:
        """评估不确定性"""
        score = 3.0  # 默认中等
        
        # 不确定性关键词
        uncertainty_keywords = {
            "可能": 0.5, "也许": 0.5, "大概": 0.5,
            "不确定": 1.0, "未知": 1.0, "不清楚": 1.0,
            "完全未知": 2.0, "无法确定": 2.0
        }
        
        for keyword, delta in uncertainty_keywords.items():
            if keyword in task:
                score += delta
        
        return min(10.0, max(0.0, score))
    
    def _assess_context_dependency(self, task: str, context: Dict) -> float:
        """评估上下文依赖"""
        score = 3.0
        
        # 基于上下文长度
        history_length = len(context.get("conversation_history", []))
        if history_length > 10:
            score += 2.0
        elif history_length > 5:
            score += 1.0
        
        # 基于依赖关键词
        dependency_keywords = ["之前", "上面", "刚才", "前述", "根据"]
        for keyword in dependency_keywords:
            if keyword in task:
                score += 1.0
        
        return min(10.0, max(0.0, score))
    
    def _assess_output_constraints(self, task: str) -> float:
        """评估输出约束"""
        score = 3.0
        
        # 格式约束关键词
        format_keywords = {
            "必须": 0.5, "只能": 0.5, "限制": 0.5,
            "JSON": 1.0, "XML": 1.0, "表格": 1.0,
            "严格按照": 1.5, "不能超过": 1.5
        }
        
        for keyword, delta in format_keywords.items():
            if keyword in task:
                score += delta
        
        return min(10.0, max(0.0, score))
    
    def _determine_level(self, total_score: float) -> ComplexityLevel:
        """确定复杂度等级"""
        for level, (low, high) in self.COMPLEXITY_THRESHOLDS.items():
            if low <= total_score < high:
                return level
        return ComplexityLevel.VERY_HIGH
    
    def _determine_reasoning_type(self, reasoning_score: float) -> str:
        """确定推理类型"""
        for reasoning_type, (low, high) in self.REASONING_THRESHOLDS.items():
            if low <= reasoning_score < high:
                return reasoning_type
        return "tree_of_thought"
```

---

## 📁 四、文件结构

```
anima-aios/
├── core/
│   ├── __init__.py
│   ├── hook_manager.py          # v6.2.4 已有
│   ├── learning_signals.py       # 学习信号检测器 ⭐ 新增
│   ├── self_reflection.py        # 自反思引擎 ⭐ 新增
│   ├── evolution_strategy.py      # 进化策略引擎 ⭐ 新增
│   ├── complexity_assessor.py     # 复杂度评估器 ⭐ 新增
│   ├── skill_distiller.py        # 技能蒸馏 ⭐ 新增
│   ├── task_queue.py             # 任务队列 ⭐ 新增
│   ├── proactive_heartbeat.py    # 主动 Heartbeat ⭐ 新增
│   └── ...
│
├── hooks/                        # v6.2.4 已有
│   └── builtin/
│       └── learning_signals.yaml # 学习信号 Hook 配置 ⭐ 新增
│
├── tests/
│   └── test_learning_growth.py   # 测试 ⭐ 新增
│
└── docs/
    └── DESIGN_v6.3.0_LEARNING_GROWTH.md  # 详细设计 ⭐ 新增
```

---

## 🧪 五、测试计划

### 5.1 单元测试

```python
# tests/test_learning_growth.py

import pytest
from anima.core.learning_signals import LearningSignalsDetector, LearningSignalType
from anima.core.self_reflection import SelfReflectionEngine
from anima.core.evolution_strategy import EvolutionStrategyEngine, EvolutionStrategy
from anima.core.complexity_assessor import ComplexityAssessor, ComplexityLevel

class TestLearningSignalsDetector:
    """学习信号检测器测试"""
    
    def test_detect_correction(self):
        detector = LearningSignalsDetector()
        signals = detector.detect_from_feedback("纠正：应该使用 Python 3.9+")
        
        assert len(signals) >= 1
        assert any(s.signal_type == LearningSignalType.CORRECTION for s in signals)
    
    def test_detect_preference(self):
        detector = LearningSignalsDetector()
        signals = detector.detect_from_feedback("更喜欢简洁的代码")
        
        assert len(signals) >= 1
        assert any(s.signal_type == LearningSignalType.PREFERENCE for s in signals)
    
    def test_confidence_assessment(self):
        detector = LearningSignalsDetector()
        signals = detector.detect_from_feedback("纠正：错误，应该是 UTF-8")
        
        # 明确的纠正应该有高置信度
        correction_signals = [s for s in signals if s.signal_type == LearningSignalType.CORRECTION]
        assert all(s.confidence.value in ["high", "very_high"] for s in correction_signals)

class TestSelfReflectionEngine:
    """自反思引擎测试"""
    
    @pytest.mark.asyncio
    async def test_standard_reflection(self):
        engine = SelfReflectionEngine()
        
        result = await engine.reflect(
            task_id="test_001",
            task_context={"task": "写一个函数"},
            task_result={"success": True, "efficiency": 0.9}
        )
        
        assert result.task_id == "test_001"
        assert 0 <= result.overall_score <= 10
        assert len(result.questions) == 3  # 标准问题数

class TestEvolutionStrategyEngine:
    """进化策略引擎测试"""
    
    def test_strategy_selection_high_error(self):
        engine = EvolutionStrategyEngine()
        
        config = engine.select_strategy({
            "error_rate": 0.4,
            "task_complexity": "medium"
        })
        
        assert config.strategy == EvolutionStrategy.REPAIR
    
    def test_strategy_selection_low_error(self):
        engine = EvolutionStrategyEngine()
        
        config = engine.select_strategy({
            "error_rate": 0.05,
            "task_complexity": "low"
        })
        
        assert config.strategy in [EvolutionStrategy.BALANCED, EvolutionStrategy.INNOVATE]

class TestComplexityAssessor:
    """复杂度评估器测试"""
    
    def test_trivial_task(self):
        assessor = ComplexityAssessor()
        
        score = assessor.assess("今天天气怎么样？", {})
        
        assert score.level == ComplexityLevel.TRIVIAL
        assert not score.reasoning_recommended
    
    def test_complex_task(self):
        assessor = ComplexityAssessor()
        
        score = assessor.assess(
            "分析以下代码的性能瓶颈并提出优化方案，考虑时间复杂度和空间复杂度",
            {}
        )
        
        assert score.level in [ComplexityLevel.HIGH, ComplexityLevel.VERY_HIGH]
        assert score.reasoning_recommended
        assert score.reasoning_type in ["chain_of_thought", "tree_of_thought"]
```

---

## 📊 六、验收标准

### 6.1 功能验收

- [ ] LearningSignalsDetector 能够检测 5 种学习信号
- [ ] 自反思引擎能够完成 3 问题评估
- [ ] 进化策略引擎能够选择 7 种策略
- [ ] 复杂度评估器能够评估 6 个维度
- [ ] 任务队列能够管理工作任务

### 6.2 性能验收

- [ ] 学习信号检测延迟 < 50ms
- [ ] 复杂度评估延迟 < 100ms
- [ ] 策略选择延迟 < 50ms

### 6.3 兼容性验收

- [ ] 与 v6.2.4 Hook 系统完全兼容
- [ ] 与现有 memory_watcher 集成

---

## 🚀 七、开发计划

### 阶段 1：学习信号系统（3 天）
- [ ] 实现 LearningSignalsDetector
- [ ] 实现信号模式匹配
- [ ] 实现置信度评估
- [ ] 单元测试

### 阶段 2：自反思引擎（2 天）
- [ ] 实现 SelfReflectionEngine
- [ ] 实现反思问题生成
- [ ] 实现评分和洞察提取
- [ ] 单元测试

### 阶段 3：进化策略系统（3 天）
- [ ] 实现 EvolutionStrategyEngine
- [ ] 实现 7 种策略
- [ ] 实现策略表现追踪
- [ ] 单元测试

### 阶段 4：复杂度评估（2 天）
- [ ] 实现 ComplexityAssessor
- [ ] 实现 6 维度评估
- [ ] 实现推理类型选择
- [ ] 单元测试

### 阶段 5：主动工作系统（3 天）
- [ ] 实现 TaskQueue
- [ ] 实现 ProactiveHeartbeat
- [ ] 与 Hook 系统集成
- [ ] 集成测试

---

## 📈 预期效果

| 维度 | 提升幅度 |
|------|---------|
| 学习信号识别率 | 90%+ |
| 反思自动化 | 100% |
| 策略切换准确率 | 85%+ |
| 复杂度评估准确率 | 85%+ |
| 推理质量 | +40% |
| 主动服务能力 | 建立 |

---

_架构只能演进，不能退化。—— 立文铁律_
_先诚实，再迭代。代码要配得上宣传。—— 清禾_
