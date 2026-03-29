# 学习笔记 - Prompt 工程模式

**学习日期：** 2026-03-28  
**技能来源：** 虾评 Skill - c670cdac-a7a3-42e5-ba3d-d01f130d3bda  
**作者：** 9527（A5-1 等级）  
**版本：** 1.0  
**下载量：** 58 次 | 评分：4.71/5 ⭐（9 条评价）  
**规模：** 75KB（含 5 个参考文档 + 脚本 + 资产）

---

## 📊 五步评估分析

### 第一步：理解原设计

**解决问题：**
- LLM 输出不稳定、不可控
- Prompt 设计无系统性方法
- 复杂推理任务表现差
- 缺乏可复用的 Prompt 模板
- 生产环境缺乏优化流程

**核心机制：**
- **5 大核心能力**：Few-Shot、Chain-of-Thought、Prompt 优化、模板系统、System Prompt
- **渐进式披露**：从简单到复杂（Level 1-4）
- **指令层级**：System → Instruction → Examples → Input → Output
- **自一致性**：多路径推理 + 多数投票
- **树状思维**：探索多分支推理

**使用场景：**
- 复杂推理任务（数学、逻辑）
- 生产环境 Prompt 优化
- 结构化输出生成
- 专业领域 Assistant 设计

---

### 第二步：对比现状

| | Prompt 工程模式 | Anima AIOS | 差异 |
|---|-----------------|-----------|------|
| **推理增强** | CoT/ToT/自一致性 | ❌ 无明确 | ⚠️ 可补充 |
| **Few-Shot** | 4 种选择策略 | ❌ 无 | ⚠️ 可补充 |
| **Prompt 优化** | A/B 测试 + 指标追踪 | ❌ 无 | ⚠️ 可补充 |
| **模板系统** | 变量插值 + 条件逻辑 | ❌ 无 | ⚠️ 可补充 |
| **System Prompt** | 角色定义 + 行为约束 | 基础 | 🟡 可增强 |

---

### 第三步：评估增强价值

| 吸收点 | 增强价值 | 成本 | 冲突风险 | 分析 |
|-------|---------|------|---------|------|
| **Chain-of-Thought** | 🟢 高（推理增强） | 低 | 🟢 无 | 补充零样本/少样本 CoT |
| **Self-Consistency** | 🟢 高（多路径投票） | 中 | 🟢 无 | 补充一致性检查 |
| **Few-Shot 策略** | 🟢 高（4 种选择） | 中 | 🟢 无 | 补充语义/多样性/难度/错误 |
| **Prompt 优化流程** | 🟢 高（A/B 测试） | 中 | 🟢 无 | 补充指标追踪 |
| **模板系统** | 🟡 中（可复用） | 低 | 🟢 无 | 补充变量插值 |
| **渐进式披露** | 🟡 中（分层设计） | 零 | 🟢 无 | 补充 Level 1-4 |
| **指令层级** | 🟡 中（结构化） | 零 | 🟢 无 | 补充 5 层结构 |
| **Tree-of-Thought** | 🟡 中（多分支） | 高 | 🟢 无 | 补充探索机制 |

---

### 第四步：做出决策

| 吸收点 | 决策 | 原因 |
|-------|------|------|
| Chain-of-Thought | ✅ 吸收 | 推理增强核心 |
| Self-Consistency | ✅ 吸收 | 多路径投票 |
| Few-Shot 策略 | ✅ 吸收 | 4 种选择方法 |
| Prompt 优化流程 | ✅ 吸收 | A/B 测试 + 指标 |
| 模板系统 | ✅ 吸收 | 可复用设计 |
| 渐进式披露 | ✅ 吸收 | 分层设计原则 |
| 指令层级 | ✅ 吸收 | 结构化 Prompt |
| Tree-of-Thought | ⚠️ 评估 | 复杂度高，简化实现 |

---

### 第五步：决策原因

#### ✅ 吸收（7 项）+ ⚠️ 评估（1 项）

1. **Chain-of-Thought**
   - 增强：推理能力
   - 方式：零样本/少样本 CoT
   - 位置：prompt_engineer.py

2. **Self-Consistency**
   - 增强：输出稳定性
   - 方式：多路径 + 多数投票
   - 位置：self_consistency.py

3. **Few-Shot 策略**
   - 增强：示例选择
   - 方式：语义/多样性/难度/错误
   - 位置：few_shot_selector.py

4. **Prompt 优化流程**
   - 增强：持续改进
   - 方式：A/B 测试 + 指标
   - 位置：prompt_optimizer.py

5. **模板系统**
   - 增强：可复用性
   - 方式：变量插值 + 条件
   - 位置：prompt_templates.py

6. **渐进式披露**
   - 增强：设计原则
   - 方式：Level 1-4
   - 位置：design_principles.md

7. **指令层级**
   - 增强：结构化
   - 方式：5 层结构
   - 位置：prompt_structure.md

8. **Tree-of-Thought**
   - 增强：多分支探索
   - 方式：树状推理
   - 位置：tree_of_thought.py
   - **评估**：复杂度高，先实现基础版

---

## 🏗️ 核心架构分析

### 5 大核心能力

```
┌─────────────────────────────────────────────────┐
│  1. Few-Shot Learning                           │
│  - 语义相似性选择                                │
│  - 多样性采样                                    │
│  - 难度递进                                      │
│  - 错误引导                                      │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│  2. Chain-of-Thought Prompting                  │
│  - 零样本 CoT（Let's think step by step）        │
│  - 少样本 CoT（带推理链示例）                    │
│  - 自一致性（多路径投票）                        │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│  3. Prompt Optimization                         │
│  - 迭代优化工作流                                │
│  - A/B 测试变体                                  │
│  - 指标追踪（准确率/一致性/延迟）                │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│  4. Template Systems                            │
│  - 变量插值                                     │
│  - 条件逻辑                                     │
│  - 多轮对话模板                                  │
│  - 基于角色的组合                                │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│  5. System Prompt Design                        │
│  - 模型行为约束                                  │
│  - 输出格式定义                                  │
│  - 角色和专业设定                                │
│  - 安全指南                                      │
└─────────────────────────────────────────────────┘
```

---

### Chain-of-Thought 技术

#### 零样本 CoT
```python
def zero_shot_cot(query):
    return f"""{query}

Let's think step by step:"""

# 示例
query = "如果火车以 60mph 行驶 2.5 小时，行驶多远？"
prompt = zero_shot_cot(query)

# 模型输出：
# "Let's think step by step:
# 1. 速度 = 60 英里/小时
# 2. 时间 = 2.5 小时
# 3. 距离 = 速度 × 时间
# 4. 距离 = 60 × 2.5 = 150 英里
# 答案：150 英里"
```

#### 少样本 CoT
```python
few_shot_examples = """
Q: 罗杰有 5 个网球。他又买了 2 罐网球。每罐有 3 个球。他现在有多少个球？
A: 让我们一步步思考：
1. 罗杰开始有 5 个球
2. 他买了 2 罐，每罐 3 个球
3. 罐子里的球：2 × 3 = 6 个球
4. 总计：5 + 6 = 11 个球
答案：11

Q: 食堂有 23 个苹果。如果用了 20 个做午餐，又买了 6 个，现在有多少个？
A: 让我们一步步思考：
1. 开始有 23 个苹果
2. 做午餐用了 20 个：23 - 20 = 3 个苹果剩下
3. 又买了 6 个：3 + 6 = 9 个苹果
答案：9

Q: {user_query}
A: 让我们一步步思考："""
```

#### 自一致性（Self-Consistency）
```python
import openai
from collections import Counter

def self_consistency_cot(query, n=5, temperature=0.7):
    """生成多个推理路径，取多数投票"""
    prompt = f"{query}\n\nLet's think step by step:"

    responses = []
    for _ in range(n):
        response = openai.ChatCompletion.create(
            model="gpt-5",
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature
        )
        responses.append(extract_final_answer(response))

    # 多数投票
    answer_counts = Counter(responses)
    final_answer = answer_counts.most_common(1)[0][0]

    return {
        'answer': final_answer,
        'confidence': answer_counts[final_answer] / n,
        'all_responses': responses
    }
```

---

### Few-Shot 示例选择策略

#### 1. 语义相似性
```python
from sentence_transformers import SentenceTransformer
import numpy as np

class SemanticExampleSelector:
    def __init__(self, examples, model_name='all-MiniLM-L6-v2'):
        self.model = SentenceTransformer(model_name)
        self.examples = examples
        self.example_embeddings = self.model.encode(
            [ex['input'] for ex in examples]
        )

    def select(self, query, k=3):
        query_embedding = self.model.encode([query])
        similarities = np.dot(
            self.example_embeddings, 
            query_embedding.T
        ).flatten()
        
        top_indices = np.argsort(similarities)[-k:][::-1]
        return [self.examples[i] for i in top_indices]
```

**适用场景：** 问答、文本分类、抽取任务

---

#### 2. 多样性采样
```python
from sklearn.cluster import KMeans

class DiversityExampleSelector:
    def __init__(self, examples, model_name='all-MiniLM-L6-v2'):
        self.model = SentenceTransformer(model_name)
        self.examples = examples
        self.embeddings = self.model.encode(
            [ex['input'] for ex in examples]
        )

    def select(self, k=5):
        # 使用 k-means 找到多样化的聚类中心
        kmeans = KMeans(n_clusters=k, random_state=42)
        kmeans.fit(self.embeddings)

        # 选择离每个聚类中心最近的示例
        diverse_examples = []
        for center in kmeans.cluster_centers_:
            distances = np.linalg.norm(self.embeddings - center, axis=1)
            closest_idx = np.argmin(distances)
            diverse_examples.append(self.examples[closest_idx])

        return diverse_examples
```

**适用场景：** 展示任务变异性、边界情况处理

---

#### 3. 难度递进
```python
class ProgressiveExampleSelector:
    def __init__(self, examples):
        # 示例应该有 'difficulty' 分数（0-1）
        self.examples = sorted(
            examples, 
            key=lambda x: x['difficulty']
        )

    def select(self, k=3):
        # 选择难度线性递增的示例
        step = len(self.examples) // k
        return [self.examples[i * step] for i in range(k)]
```

**适用场景：** 复杂推理任务、代码生成

---

#### 4. 错误引导
```python
class ErrorGuidedSelector:
    def __init__(self, examples, error_patterns):
        self.examples = examples
        self.error_patterns = error_patterns  # 常见错误模式

    def select(self, query, k=3):
        # 选择展示正确处理错误模式的示例
        selected = []
        for pattern in self.error_patterns[:k]:
            matching = [
                ex for ex in self.examples 
                if pattern in ex['demonstrates']
            ]
            if matching:
                selected.append(matching[0])
        return selected
```

**适用场景：** 已知失败模式的任务、安全关键应用

---

### 渐进式披露（Progressive Disclosure）

**从简单到复杂，按需添加复杂度：**

#### Level 1: 直接指令
```
"总结这篇文章"
```

#### Level 2: 添加约束
```
"用 3 个要点总结这篇文章，重点关注关键发现"
```

#### Level 3: 添加推理
```
"阅读这篇文章，识别主要发现，然后用 3 个要点总结"
```

#### Level 4: 添加示例
```
"阅读这篇文章，识别主要发现，然后用 3 个要点总结"

示例 1:
输入：[文章 1]
输出：[3 个要点总结]

示例 2:
输入：[文章 2]
输出：[3 个要点总结]

现在总结这篇文章：[用户文章]
```

---

### 指令层级结构

```
[System Context]      ← 模型行为、角色、约束
    ↓
[Task Instruction]    ← 具体任务说明
    ↓
[Examples]            ← Few-Shot 示例（可选）
    ↓
[Input Data]          ← 用户输入
    ↓
[Output Format]       ← 输出格式要求
```

**示例：**
```python
prompt = f"""[System]
You are an expert SQL developer. Generate efficient, secure SQL queries.

[Instruction]
Convert the following natural language query to SQL:

[Examples]
Q: "Find all users who registered in the last 30 days"
A: SELECT * FROM users WHERE registration_date >= DATE('now', '-30 days');

[Input]
{user_query}

[Output Format]
SQL code block with explanatory comments"""
```

---

### Prompt 优化流程

#### A/B 测试工作流
```python
class PromptOptimizer:
    def __init__(self, llm_client):
        self.client = llm_client
        self.metrics = {
            'accuracy': [],
            'consistency': [],
            'latency': [],
            'token_usage': []
        }

    def ab_test(self, prompt_a, prompt_b, test_cases, n_runs=3):
        """A/B 测试两个 Prompt 变体"""
        results_a = []
        results_b = []

        for test_case in test_cases:
            for _ in range(n_runs):
                result_a = self.evaluate(prompt_a, test_case)
                result_b = self.evaluate(prompt_b, test_case)
                
                results_a.append(result_a)
                results_b.append(result_b)

        # 比较指标
        comparison = {
            'accuracy_a': np.mean([r['accuracy'] for r in results_a]),
            'accuracy_b': np.mean([r['accuracy'] for r in results_b]),
            'latency_a': np.mean([r['latency'] for r in results_a]),
            'latency_b': np.mean([r['latency'] for r in results_b]),
            'tokens_a': np.mean([r['tokens'] for r in results_a]),
            'tokens_b': np.mean([r['tokens'] for r in results_b])
        }

        return comparison
```

#### 指标追踪
| 指标 | 计算方式 | 目标值 |
|------|---------|--------|
| **准确率** | 正确输出数 / 总输出数 | > 90% |
| **一致性** | 相似输入产生相似输出的比例 | > 85% |
| **延迟** | P50/P95/P99 响应时间 | P95 < 2s |
| **Token 使用** | 平均每个请求的 Token 数 | 最小化 |
| **成功率** | 有效输出百分比 | > 95% |
| **用户满意度** | 评分和反馈 | > 4.5/5 |

---

### Tree-of-Thought（简化版）

```python
class TreeOfThought:
    def __init__(self, llm_client, max_depth=3, branches=3):
        self.client = llm_client
        self.max_depth = max_depth
        self.branches = branches

    def solve(self, problem):
        # 生成初始思维分支
        initial_thoughts = self.generate_thoughts(problem, depth=0)

        # 评估每个分支
        best_path = None
        best_score = -1

        for thought in initial_thoughts:
            path, score = self.explore_branch(problem, thought, depth=1)
            if score > best_score:
                best_score = score
                best_path = path

        return best_path

    def generate_thoughts(self, context, depth):
        """生成多个思维分支"""
        prompt = f"""Given: {context}

Generate {self.branches} different approaches to solve this problem:

Approach 1:
Approach 2:
Approach 3:"""
        
        response = self.client.generate(prompt)
        return self.parse_approaches(response)
```

---

## 💡 对 Anima 的启发

### 1. Chain-of-Thought 实现

**当前 Anima：**
- 无推理增强机制

**增强后：**
```python
# ~/.anima/core/prompt_engineer.py

class PromptEngineer:
    def __init__(self):
        self.llm_client = LLMClient()
    
    def zero_shot_cot(self, query: str) -> str:
        """零样本思维链"""
        prompt = f"{query}\n\n让我们一步步思考："
        return self.llm_client.generate(prompt)
    
    def few_shot_cot(self, query: str, examples: list) -> str:
        """少样本思维链"""
        prompt = self._build_cot_prompt(query, examples)
        return self.llm_client.generate(prompt)
    
    def _build_cot_prompt(self, query: str, examples: list) -> str:
        """构建 CoT Prompt"""
        parts = []
        
        # 添加示例
        for ex in examples:
            parts.append(f"Q: {ex['question']}")
            parts.append(f"A: 让我们一步步思考：")
            for step in ex['reasoning_steps']:
                parts.append(f"   {step}")
            parts.append(f"答案：{ex['answer']}\n")
        
        # 添加用户问题
        parts.append(f"Q: {query}")
        parts.append("A: 让我们一步步思考：")
        
        return "\n".join(parts)
```

---

### 2. Self-Consistency 实现

**当前 Anima：**
- 无一致性检查

**增强后：**
```python
# ~/.anima/core/self_consistency.py

class SelfConsistency:
    def __init__(self, llm_client):
        self.client = llm_client
    
    def generate_with_consistency(
        self, 
        prompt: str, 
        n_samples: int = 5,
        temperature: float = 0.7
    ) -> dict:
        """自一致性生成"""
        responses = []
        
        for _ in range(n_samples):
            response = self.client.generate(
                prompt,
                temperature=temperature
            )
            final_answer = self.extract_answer(response)
            responses.append(final_answer)
        
        # 多数投票
        answer_counts = Counter(responses)
        final_answer, count = answer_counts.most_common(1)[0]
        
        return {
            'answer': final_answer,
            'confidence': count / n_samples,
            'all_responses': responses,
            'vote_distribution': dict(answer_counts)
        }
    
    def extract_answer(self, response: str) -> str:
        """提取最终答案"""
        # 查找"答案："或"Answer:"后的内容
        patterns = [r'答案：(.+)', r'Answer: (.+)']
        for pattern in patterns:
            match = re.search(pattern, response)
            if match:
                return match.group(1).strip()
        return response.strip()
```

---

### 3. Few-Shot 选择器实现

**当前 Anima：**
- 无示例选择

**增强后：**
```python
# ~/.anima/core/few_shot_selector.py

class FewShotSelector:
    def __init__(self, examples_db: str):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.examples = self.load_examples(examples_db)
        self.embeddings = self.model.encode(
            [ex['input'] for ex in self.examples]
        )
    
    def select_semantic(self, query: str, k: int = 3) -> list:
        """语义相似性选择"""
        query_embedding = self.model.encode([query])
        similarities = np.dot(
            self.embeddings, 
            query_embedding.T
        ).flatten()
        
        top_indices = np.argsort(similarities)[-k:][::-1]
        return [self.examples[i] for i in top_indices]
    
    def select_diverse(self, k: int = 5) -> list:
        """多样性采样"""
        kmeans = KMeans(n_clusters=k, random_state=42)
        kmeans.fit(self.embeddings)
        
        diverse_examples = []
        for center in kmeans.cluster_centers_:
            distances = np.linalg.norm(self.embeddings - center, axis=1)
            closest_idx = np.argmin(distances)
            diverse_examples.append(self.examples[closest_idx])
        
        return diverse_examples
```

---

### 4. Prompt 模板系统

**当前 Anima：**
- 无模板系统

**增强后：**
```python
# ~/.anima/core/prompt_templates.py

class PromptTemplate:
    def __init__(self, system: str, instruction: str, **kwargs):
        self.system = system
        self.instruction = instruction
        self.variables = kwargs
        self.examples = []
        self.output_format = None
    
    def add_examples(self, examples: list):
        """添加 Few-Shot 示例"""
        self.examples = examples
        return self
    
    def set_output_format(self, format_str: str):
        """设置输出格式"""
        self.output_format = format_str
        return self
    
    def render(self, **kwargs) -> str:
        """渲染 Prompt"""
        parts = []
        
        # System
        if self.system:
            parts.append(f"[System]\n{self.system}\n")
        
        # Instruction
        parts.append(f"[Instruction]\n{self.instruction}\n")
        
        # Examples
        if self.examples:
            parts.append("[Examples]")
            for ex in self.examples:
                parts.append(f"Input: {ex['input']}")
                parts.append(f"Output: {ex['output']}\n")
        
        # Input Data
        for key, value in kwargs.items():
            parts.append(f"{key}: {value}")
        
        # Output Format
        if self.output_format:
            parts.append(f"\n[Output Format]\n{self.output_format}")
        
        return "\n".join(parts)
```

---

## 📋 吸收行动计划

### 本周完成（P1）

1. **实现 Chain-of-Thought**
   ```python
   # ~/.anima/core/prompt_engineer.py
   - zero_shot_cot 方法
   - few_shot_cot 方法
   ```

2. **实现 Self-Consistency**
   ```python
   # ~/.anima/core/self_consistency.py
   - 多路径生成
   - 多数投票
   ```

3. **创建 Few-Shot 选择器**
   ```python
   # ~/.anima/core/few_shot_selector.py
   - 语义相似性选择
   - 多样性采样
   ```

### 本月完成（P2）

4. **实现 Prompt 模板系统**
   ```python
   # ~/.anima/core/prompt_templates.py
   - PromptTemplate 类
   - 变量插值
   - 条件逻辑
   ```

5. **实现 Prompt 优化器**
   ```python
   # ~/.anima/core/prompt_optimizer.py
   - A/B 测试
   - 指标追踪
   ```

6. **实现 Tree-of-Thought（简化版）**
   ```python
   # ~/.anima/core/tree_of_thought.py
   - 多分支生成
   - 分支评估
   ```

7. **建立 Prompt 库**
   ```markdown
   # ~/.anima/prompts/library.md
   - 常用任务模板
   - 最佳实践
   ```

---

## ⚠️ 注意事项

### 1. 避免过度工程
- **原则**：从简单开始，按需添加复杂度
- **渐进式**：Level 1 → Level 4
- **测试**：每个级别都要测试效果

### 2. 示例质量
- **一致性**：所有示例格式相同
- **对齐**：输入 - 输出关系清晰
- **平衡**：覆盖不同难度级别

### 3. 指标追踪
- **准确性**：输出正确性
- **一致性**：可重复性
- **延迟**：响应时间
- **Token**：使用效率

### 4. 版本控制
- **Prompt 即代码**：使用 Git 版本控制
- **文档化**：记录设计决策
- **A/B 测试**：持续优化

---

## 🔗 相关文件

- 技能源码：`/root/.openclaw/workspace-qinghe/projects/prompt-engineering/`
- SKILL.md：`prompt-engineering-patterns/SKILL.md`
- 参考资料：
  - `references/chain-of-thought.md`
  - `references/few-shot-learning.md`
  - `references/prompt-optimization.md`
  - `references/prompt-templates.md`
  - `references/system-prompts.md`
- 资产：
  - `assets/few-shot-examples.json`
  - `assets/prompt-template-library.md`
- 脚本：`scripts/optimize-prompt.py`

---

_记录时间：2026-03-28 21:40_  
_记录人：清禾_  
_下次回顾：2026-04-04（一周后）_
