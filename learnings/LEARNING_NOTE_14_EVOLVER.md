# 学习笔记 - Evolver（进化器）v1.32.1

**学习日期：** 2026-03-29  
**技能来源：** 技能仓库 - evolver-1.32.1.zip  
**版本：** 1.32.1  
**类型：** 高优先级（与 Anima 核心能力相关）  
**规模：** 50+ 源文件，完整进化引擎

---

## 📊 五步评估分析

### 第一步：理解原设计

**解决问题：**
- Agent 无法自主进化
- 需要手动识别改进点
- 进化过程无协议约束
- 缺乏技能蒸馏机制

**核心机制：**
- **GEP 协议**：基因（Genes）+ 胶囊（Capsules）+ 事件（Events）
- **A2A 协议**：Agent-to-Agent 通信
- **进化策略**：7 种策略（balanced/innovate/harden/repair-only 等）
- **技能蒸馏**：从成功胶囊中提取通用能力
- **记忆图**：结构化记忆存储
- **自动修复**：检测失败并建议补丁

**使用场景：**
- 自主进化循环
- 技能发布到 EvoMap
- 多 Agent 协作进化
- 失败自动修复

---

### 第二步：对比现状

| | Evolver | Anima AIOS | 差异 |
|---|---------|-----------|------|
| **进化协议** | GEP（基因/胶囊/事件） | ❌ 无 | ⚠️ 可借鉴 |
| **进化策略** | 7 种策略 | ❌ 无 | ⚠️ 可补充 |
| **技能蒸馏** | 从胶囊提取通用能力 | ❌ 无 | ⚠️ 可补充 |
| **A2A 通信** | EvoMap 网络集成 | ❌ 无 | ❌ 不吸收（依赖外部） |
| **记忆图** | 结构化图存储 | 🟡 部分（5 层记忆） | 🟡 可增强 |
| **自动修复** | 检测失败→建议补丁 | ❌ 无 | ⚠️ 可补充 |

---

### 第三步：评估增强价值

| 吸收点 | 增强价值 | 成本 | 冲突风险 | 分析 |
|-------|---------|------|---------|------|
| **GEP 协议** | 🟡 中（结构化进化） | 高 | 🟢 无 | 基因/胶囊/事件三元组 |
| **进化策略** | 🟢 高（7 种模式） | 低 | 🟢 无 | 平衡/创新/加固/仅修复等 |
| **技能蒸馏** | 🟢 高（提取通用能力） | 中 | 🟢 无 | 从成功胶囊提炼 |
| **记忆图** | 🟡 中（结构化存储） | 中 | 🟢 无 | 补充 Anima 5 层记忆 |
| **自动修复** | 🟢 高（失败检测） | 中 | 🟢 无 | 检测→建议→修复 |
| **A2A 网络** | ❌ 负（依赖外部） | 高 | 🟠 中 | ❌ 不吸收 |

---

### 第四步：做出决策

| 吸收点 | 决策 | 原因 |
|-------|------|------|
| GEP 协议 | ✅ 参考 | 结构化进化思路 |
| 进化策略 | ✅ 吸收 | 7 种策略模式 |
| 技能蒸馏 | ✅ 吸收 | 提取通用能力 |
| 记忆图 | ✅ 参考 | 结构化存储 |
| 自动修复 | ✅ 吸收 | 失败检测机制 |
| A2A 网络 | ❌ 拒绝 | 依赖 EvoMap 外部服务 |

---

### 第五步：决策原因

#### ✅ 吸收（5 项）+ ❌ 拒绝（1 项）

1. **进化策略（7 种模式）**
   - 增强：进化方向控制
   - 方式：balanced/innovate/harden/repair-only/early-stabilize/steady-state/auto
   - 位置：evolution_strategy.py

2. **技能蒸馏**
   - 增强：从成功提取通用能力
   - 方式：分析成功胶囊→提炼通用模式
   - 位置：skill_distiller.py

3. **自动修复**
   - 增强：失败检测与修复
   - 方式：检测失败→分析根因→建议补丁
   - 位置：auto_repair.py

4. **GEP 协议（参考）**
   - 增强：结构化进化
   - 方式：基因（能力）+ 胶囊（组合）+ 事件（触发）
   - 位置：gep_protocol.py

5. **记忆图（参考）**
   - 增强：结构化记忆
   - 方式：图结构存储关系
   - 位置：memory_graph.py

6. **A2A 网络**
   - ❌ 拒绝：依赖 EvoMap 外部服务
   - Anima 使用 Vega 消息系统（已足够）

---

## 🏗️ 核心架构分析

### 进化策略（7 种模式）

| 策略 | repair | optimize | innovate | 适用场景 |
|------|--------|----------|----------|---------|
| **balanced** | 20% | 30% | 50% | 正常操作，稳定增长 |
| **innovate** | 5% | 15% | 80% | 系统稳定，最大化新功能 |
| **harden** | 40% | 40% | 20% | 大变化后，专注稳定性 |
| **repair-only** | 80% | 20% | 0% | 紧急状态，先修复 |
| **early-stabilize** | 60% | 25% | 15% | 早期周期，先修复再创新 |
| **steady-state** | 60% | 30% | 10% | 进化饱和，维持现有 |
| **auto** | 自适应 | 自适应 | 自适应 | 根据周期数自动选择 |

**自动检测逻辑：**
```javascript
// 前 5 个周期 → early-stabilize（先修复）
if (cycleCount < 5) {
  return 'early-stabilize';
}

// 修复率>50% → harden（需要加固）
if (repairRatio > 0.5) {
  return 'harden';
}

// 默认 → balanced（平衡）
return 'balanced';
```

---

### 技能蒸馏流程

**Step 1: 收集蒸馏数据**
```javascript
function collectDistillationData() {
  // 1. 读取所有胶囊（capsules.json + capsules.jsonl）
  var capsules = loadAllCapsules();
  
  // 2. 筛选成功胶囊（成功率≥70%）
  var successCapsules = capsules.filter(c => 
    c.outcome.status === 'success' && 
    c.outcome.score >= 0.7
  );
  
  // 3. 读取事件日志（events.jsonl）
  var events = loadEvents();
  
  // 4. 读取记忆图（memory_graph.jsonl）
  var graph = loadMemoryGraph();
  
  return { capsules: successCapsules, events, graph };
}
```

**Step 2: 按能力分组**
```javascript
function groupByCapability(capsules) {
  var grouped = {};
  
  capsules.forEach(function(c) {
    var capability = c.capability || 'unknown';
    if (!grouped[capability]) {
      grouped[capability] = [];
    }
    grouped[capability].push(c);
  });
  
  return grouped;
}
```

**Step 3: 提炼通用模式**
```javascript
function distillPatterns(groupedCapsules) {
  var distilled = [];
  
  Object.keys(groupedCapsules).forEach(function(capability) {
    var caps = groupedCapsules[capability];
    
    // 至少需要 10 个胶囊才能蒸馏
    if (caps.length < DISTILLER_MIN_CAPSULES) {
      return;
    }
    
    // 提取共同模式
    var pattern = extractCommonPattern(caps);
    
    // 创建蒸馏基因
    var distilledGene = {
      id: 'gene_distilled_' + capability,
      type: 'distilled',
      capability: capability,
      pattern: pattern,
      sourceCapsules: caps.map(c => c.id),
      confidence: calculateConfidence(caps)
    };
    
    distilled.push(distilledGene);
  });
  
  return distilled;
}
```

**Step 4: 发布蒸馏基因**
```javascript
function publishDistilledGenes(distilled) {
  var assetsDir = getGepAssetsDir();
  
  // 保存到 genes.json
  var genesFile = path.join(assetsDir, 'genes.json');
  var genes = readJson(genesFile);
  
  // 添加蒸馏基因（最多 12 个）
  genes.genes = genes.genes || [];
  genes.genes.push(...distilled.slice(0, DISTILLED_MAX_FILES));
  
  writeJson(genesFile, genes);
  
  // 记录蒸馏日志
  appendJsonl(distillerLogPath(), {
    type: 'distillation',
    timestamp: new Date().toISOString(),
    genesCount: distilled.length
  });
}
```

---

### 自动修复流程

**Step 1: 检测失败**
```javascript
function detectFailures() {
  // 1. 扫描记忆文件中的错误
  var errors = scanMemoryForErrors();
  
  // 2. 扫描事件日志中的失败胶囊
  var failedCapsules = scanFailedCapsules();
  
  // 3. 扫描执行跟踪中的异常
  var exceptions = scanExecutionTraces();
  
  return { errors, failedCapsules, exceptions };
}
```

**Step 2: 分析根因**
```javascript
function analyzeRootCause(failure) {
  // 1. 提取失败信号
  var signals = extractSignals(failure);
  
  // 2. 匹配已知模式
  var matchedPattern = matchPattern(signals);
  
  // 3. 生成修复假设
  var hypothesis = generateHypothesis(matchedPattern);
  
  return { signals, pattern: matchedPattern, hypothesis };
}
```

**Step 3: 建议补丁**
```javascript
function suggestPatch(hypothesis) {
  // 1. 构建修复提示
  var prompt = buildRepairPrompt(hypothesis);
  
  // 2. 调用 LLM 生成补丁
  var patch = llm.generate(prompt);
  
  // 3. 验证补丁
  var valid = validatePatch(patch);
  
  return { patch, valid };
}
```

**Step 4: 应用修复**
```javascript
function applyRepair(patch) {
  // 1. Git 备份
  git.backup();
  
  // 2. 应用补丁
  fs.writeFileSync(patch.filePath, patch.content);
  
  // 3. 测试验证
  var passed = runTests();
  
  // 4. 如果失败，回滚
  if (!passed) {
    git.rollback();
    return { success: false, rolledBack: true };
  }
  
  // 5. 提交修复
  git.commit('Auto-repair: ' + patch.description);
  
  return { success: true, rolledBack: false };
}
```

---

### GEP 协议（基因/胶囊/事件）

**基因（Genes）：** 基础能力单元
```json
{
  "id": "gene_001",
  "type": "capability",
  "name": "error_handling",
  "description": "错误处理能力",
  "code": "...",
  "tests": ["test_001", "test_002"],
  "dependencies": []
}
```

**胶囊（Capsules）：** 基因组合
```json
{
  "id": "capsule_001",
  "genes": ["gene_001", "gene_002"],
  "context": "web_server",
  "outcome": {
    "status": "success",
    "score": 0.85,
    "metrics": {...}
  }
}
```

**事件（Events）：** 触发记录
```json
{
  "id": "event_001",
  "timestamp": "2026-03-29T02:30:00Z",
  "type": "capsule_execution",
  "capsuleId": "capsule_001",
  "signals": ["error_detected", "retry_success"],
  "outcome": "success"
}
```

---

## 💡 对 Anima 的启发

### 1. 进化策略实现

**当前 Anima：**
- 无进化策略概念

**增强后：**
```python
# ~/.anima/core/evolution_strategy.py

from enum import Enum

class EvolutionStrategy(Enum):
    BALANCED = "balanced"           # 平衡（20% 修复/30% 优化/50% 创新）
    INNOVATE = "innovate"           # 创新（5%/15%/80%）
    HARDEN = "harden"               # 加固（40%/40%/20%）
    REPAIR_ONLY = "repair-only"     # 仅修复（80%/20%/0%）
    EARLY_STABILIZE = "early-stabilize"  # 早期稳定（60%/25%/15%）
    STEADY_STATE = "steady-state"   # 稳态（60%/30%/10%）
    AUTO = "auto"                   # 自动选择

class StrategyResolver:
    def __init__(self):
        self.strategies = {
            EvolutionStrategy.BALANCED: {
                'repair': 0.20,
                'optimize': 0.30,
                'innovate': 0.50,
                'repairLoopThreshold': 0.50,
                'label': '平衡',
                'description': '正常操作，稳定增长'
            },
            EvolutionStrategy.INNOVATE: {
                'repair': 0.05,
                'optimize': 0.15,
                'innovate': 0.80,
                'repairLoopThreshold': 0.30,
                'label': '创新聚焦',
                'description': '系统稳定，最大化新功能'
            },
            # ... 其他策略
        }
    
    def resolve(self, cycle_count: int, repair_ratio: float) -> EvolutionStrategy:
        """解析进化策略"""
        # 自动检测逻辑
        if cycle_count < 5:
            # 前 5 个周期 → 早期稳定
            return EvolutionStrategy.EARLY_STABILIZE
        
        if repair_ratio > 0.5:
            # 修复率>50% → 需要加固
            return EvolutionStrategy.HARDEN
        
        # 默认 → 平衡
        return EvolutionStrategy.BALANCED
    
    def get_allocation(self, strategy: EvolutionStrategy) -> dict:
        """获取资源分配比例"""
        return self.strategies[strategy]
```

---

### 2. 技能蒸馏实现

**当前 Anima：**
- 无技能蒸馏机制

**增强后：**
```python
# ~/.anima/core/skill_distiller.py

class SkillDistiller:
    MIN_CAPSULES = 10  # 至少需要 10 个胶囊
    MIN_SUCCESS_RATE = 0.7  # 成功率≥70%
    MAX_DISTILLED = 12  # 最多 12 个蒸馏基因
    
    def __init__(self):
        self.cosmos_dir = Path("~/.anima/cosmos/").expanduser()
    
    def distill(self) -> list:
        """执行技能蒸馏"""
        # Step 1: 收集蒸馏数据
        data = self.collect_distillation_data()
        
        # Step 2: 按能力分组
        grouped = self.group_by_capability(data['capsules'])
        
        # Step 3: 提炼通用模式
        distilled = self.distill_patterns(grouped)
        
        # Step 4: 发布蒸馏基因
        self.publish_distilled_genes(distilled)
        
        return distilled
    
    def collect_distillation_data(self) -> dict:
        """收集蒸馏数据"""
        # 1. 读取所有成功胶囊
        capsules = self.load_success_capsules()
        
        # 2. 读取事件日志
        events = self.load_events()
        
        # 3. 读取记忆图
        graph = self.load_memory_graph()
        
        return {
            'capsules': capsules,
            'events': events,
            'graph': graph
        }
    
    def load_success_capsules(self) -> list:
        """加载成功胶囊"""
        capsules = self.load_all_capsules()
        
        # 筛选成功率≥70% 的胶囊
        success_capsules = [
            c for c in capsules
            if c.get('outcome', {}).get('status') == 'success'
            and c.get('outcome', {}).get('score', 0) >= self.MIN_SUCCESS_RATE
        ]
        
        return success_capsules
    
    def group_by_capability(self, capsules: list) -> dict:
        """按能力分组"""
        grouped = defaultdict(list)
        
        for capsule in capsules:
            capability = capsule.get('capability', 'unknown')
            grouped[capability].append(capsule)
        
        return grouped
    
    def distill_patterns(self, grouped: dict) -> list:
        """提炼通用模式"""
        distilled = []
        
        for capability, capsules in grouped.items():
            # 至少需要 MIN_CAPSULES 个胶囊
            if len(capsules) < self.MIN_CAPSULES:
                continue
            
            # 提取共同模式
            pattern = self.extract_common_pattern(capsules)
            
            # 创建蒸馏基因
            distilled_gene = {
                'id': f'gene_distilled_{capability}',
                'type': 'distilled',
                'capability': capability,
                'pattern': pattern,
                'source_capsules': [c['id'] for c in capsules],
                'confidence': self.calculate_confidence(capsules)
            }
            
            distilled.append(distilled_gene)
        
        return distilled[:self.MAX_DISTILLED]
    
    def extract_common_pattern(self, capsules: list) -> dict:
        """提取共同模式"""
        # 分析所有胶囊的共同特征
        common_features = []
        
        # 提取共同的输入模式
        input_patterns = [c.get('input_pattern') for c in capsules if c.get('input_pattern')]
        if input_patterns:
            common_features.append({
                'type': 'input_pattern',
                'value': self.find_common_substring(input_patterns)
            })
        
        # 提取共同的输出模式
        output_patterns = [c.get('output_pattern') for c in capsules if c.get('output_pattern')]
        if output_patterns:
            common_features.append({
                'type': 'output_pattern',
                'value': self.find_common_substring(output_patterns)
            })
        
        # 提取共同的错误处理
        error_handlers = [c.get('error_handler') for c in capsules if c.get('error_handler')]
        if error_handlers:
            common_features.append({
                'type': 'error_handler',
                'value': self.find_most_common(error_handlers)
            })
        
        return {
            'features': common_features,
            'capsule_count': len(capsules),
            'avg_score': sum(c.get('outcome', {}).get('score', 0) for c in capsules) / len(capsules)
        }
    
    def calculate_confidence(self, capsules: list) -> float:
        """计算置信度"""
        if not capsules:
            return 0.0
        
        # 基于胶囊数量和平均成功率计算
        count_factor = min(1.0, len(capsules) / 20)  # 20 个胶囊达到满分
        score_factor = sum(c.get('outcome', {}).get('score', 0) for c in capsules) / len(capsules)
        
        return (count_factor + score_factor) / 2
```

---

### 3. 自动修复实现

**当前 Anima：**
- 无自动修复机制

**增强后：**
```python
# ~/.anima/core/auto_repair.py

class AutoRepair:
    def __init__(self):
        self.git_backup = GitBackup()
    
    def detect_and_repair(self) -> dict:
        """检测失败并自动修复"""
        # Step 1: 检测失败
        failures = self.detect_failures()
        
        if not failures:
            return {'status': 'no_failures'}
        
        # Step 2: 分析根因
        analysis = self.analyze_root_cause(failures)
        
        # Step 3: 建议补丁
        patch = self.suggest_patch(analysis)
        
        if not patch['valid']:
            return {'status': 'patch_invalid', 'reason': patch['reason']}
        
        # Step 4: 应用修复
        result = self.apply_repair(patch)
        
        return result
    
    def detect_failures(self) -> list:
        """检测失败"""
        failures = []
        
        # 1. 扫描记忆文件中的错误
        errors = self.scan_memory_for_errors()
        failures.extend(errors)
        
        # 2. 扫描失败胶囊
        failed_capsules = self.scan_failed_capsules()
        failures.extend(failed_capsules)
        
        # 3. 扫描执行跟踪中的异常
        exceptions = self.scan_execution_traces()
        failures.extend(exceptions)
        
        return failures
    
    def analyze_root_cause(self, failures: list) -> dict:
        """分析根因"""
        # 1. 提取失败信号
        signals = self.extract_signals(failures)
        
        # 2. 匹配已知模式
        matched_pattern = self.match_pattern(signals)
        
        # 3. 生成修复假设
        hypothesis = self.generate_hypothesis(matched_pattern)
        
        return {
            'signals': signals,
            'pattern': matched_pattern,
            'hypothesis': hypothesis
        }
    
    def suggest_patch(self, analysis: dict) -> dict:
        """建议补丁"""
        # 1. 构建修复提示
        prompt = self.build_repair_prompt(analysis)
        
        # 2. 调用 LLM 生成补丁
        patch_content = self.llm.generate(prompt)
        
        # 3. 验证补丁
        valid = self.validate_patch(patch_content)
        
        return {
            'content': patch_content,
            'valid': valid,
            'reason': '' if valid else '验证失败'
        }
    
    def apply_repair(self, patch: dict) -> dict:
        """应用修复"""
        # 1. Git 备份
        backup_commit = self.git_backup.create_backup()
        
        try:
            # 2. 应用补丁
            self.write_patch(patch['content'])
            
            # 3. 测试验证
            passed = self.run_tests()
            
            if not passed:
                # 4. 如果失败，回滚
                self.git_backup.rollback(backup_commit)
                return {
                    'status': 'failed',
                    'rolled_back': True,
                    'reason': '测试失败'
                }
            
            # 5. 提交修复
            self.git_backup.commit(f'Auto-repair: {patch["description"]}')
            
            return {
                'status': 'success',
                'rolled_back': False
            }
        
        except Exception as e:
            # 异常回滚
            self.git_backup.rollback(backup_commit)
            return {
                'status': 'failed',
                'rolled_back': True,
                'reason': str(e)
            }
```

---

## 📋 吸收行动计划

### 本周完成（P1）

1. **实现进化策略**
   ```python
   # ~/.anima/core/evolution_strategy.py
   - 7 种策略模式
   - 自动检测逻辑
   - 资源分配比例
   ```

2. **实现技能蒸馏**
   ```python
   # ~/.anima/core/skill_distiller.py
   - 收集蒸馏数据
   - 按能力分组
   - 提炼通用模式
   - 发布蒸馏基因
   ```

3. **实现自动修复**
   ```python
   # ~/.anima/core/auto_repair.py
   - 检测失败
   - 分析根因
   - 建议补丁
   - 应用修复
   ```

### 本月完成（P2）

4. **实现 GEP 协议（简化版）**
   ```python
   # ~/.anima/core/gep_protocol.py
   - 基因（基础能力）
   - 胶囊（能力组合）
   - 事件（触发记录）
   ```

5. **实现记忆图**
   ```python
   # ~/.anima/core/memory_graph.py
   - 图结构存储
   - 关系查询
   ```

---

## ⚠️ 注意事项

### 1. 复杂度管理
- Evolver 非常复杂（50+ 文件）
- Anima 应该**简化实现**，先核心后扩展
- 优先级：进化策略 > 技能蒸馏 > 自动修复 > GEP 协议

### 2. 不吸收内容
- **A2A 网络**：依赖 EvoMap 外部服务
- **EvoMap Hub 集成**：Anima 使用 Vega 消息系统
- **GitHub 自动 Issue**：过于复杂，暂不需要

### 3. 与现有架构整合
- GEP 协议 → 整合到认知宇宙架构
- 技能蒸馏 → 整合到 distill_engine
- 自动修复 → 整合到 self_improver

---

## 🔗 相关文件

- 技能源码：`/home/技能仓库/evolver-1.32.1.zip`
- 解压目录：`/tmp/evolver-skill/`
- 核心代码：
  - `src/evolve.js` - 主进化循环
  - `src/gep/strategy.js` - 进化策略
  - `src/gep/skillDistiller.js` - 技能蒸馏
  - `src/gep/memoryGraph.js` - 记忆图

---

## 📋 补充核心机制（已深入阅读）

### 记忆图（Memory Graph）

**核心功能：**
```javascript
// 1. 错误签名归一化（稳定哈希）
function normalizeErrorSignature(text) {
  return text
    .toLowerCase()
    .replace(/[a-z]:\\[^ \n\r\t]+/gi, '<path>')  // 路径归一化
    .replace(/\/[^ \n\r\t]+/g, '<path>')
    .replace(/\b0x[0-9a-f]+\b/gi, '<hex>')       // 十六进制归一化
    .replace(/\b\d+\b/g, '<n>')                  // 数字归一化
    .replace(/\s+/g, ' ')                        // 空白归一化
    .slice(0, 220);
}

// 2. 信号归一化（用于匹配）
function normalizeSignalsForMatching(signals) {
  const out = [];
  for (const s of signals) {
    if (s.startsWith('errsig:')) {
      const norm = normalizeErrorSignature(s.slice('errsig:'.length));
      if (norm) out.push(`errsig_norm:${stableHash(norm)}`);  // 错误签名哈希
      continue;
    }
    out.push(s);
  }
  return out;
}

// 3. Jaccard 相似度计算
function jaccard(aList, bList) {
  const a = new Set(normalizeSignalsForMatching(aList));
  const b = new Set(normalizeSignalsForMatching(bList));
  if (a.size === 0 && b.size === 0) return 1;
  if (a.size === 0 || b.size === 0) return 0;
  let inter = 0;
  for (const x of a) if (b.has(x)) inter++;
  const union = a.size + b.size - inter;
  return union === 0 ? 0 : inter / union;
}

// 4. 记忆图查询（基于信号相似度）
function getAdvice(signals, opts) {
  const signalKey = computeSignalKey(signals);  // 信号哈希键
  const entries = tryReadMemoryGraphEvents(opts.limitLines || 2000);
  
  // 查找相似度>0.5 的历史记录
  const matches = entries.filter(e => {
    const sim = jaccard(signals, e.signals);
    return sim > 0.5;
  });
  
  // 分析成功/失败模式
  const successMatches = matches.filter(m => m.outcome === 'success');
  const failedMatches = matches.filter(m => m.outcome === 'failed');
  
  // 生成建议
  if (successMatches.length > failedMatches.length) {
    return {
      recommendation: 'continue',
      explanation: 'Similar signal patterns succeeded historically',
      confidence: successMatches.length / (successMatches.length + failedMatches.length)
    };
  } else {
    return {
      recommendation: 'change',
      explanation: 'Similar signal patterns failed historically',
      confidence: failedMatches.length / (successMatches.length + failedMatches.length),
      bannedGeneIds: extractBannedGenes(failedMatches)
    };
  }
}
```

**对 Anima 的启发：**
- 错误签名归一化 → 避免重复记录相同错误
- 信号哈希键 → 快速匹配历史模式
- Jaccard 相似度 → 量化信号相似性
- 成功/失败分析 → 基于历史数据决策

---

### 反思机制（Reflection）

**核心逻辑：**
```javascript
// 反思触发条件
const REFLECTION_INTERVAL_CYCLES = 5;  // 每 5 个周期
const REFLECTION_COOLDOWN_MS = 30 * 60 * 1000;  // 30 分钟冷却

function shouldReflect({ cycleCount, recentEvents }) {
  // 1. 周期数检查
  if (cycleCount < REFLECTION_INTERVAL_CYCLES) return false;
  if (cycleCount % REFLECTION_INTERVAL_CYCLES !== 0) return false;
  
  // 2. 冷却时间检查
  const logPath = getReflectionLogPath();
  if (fs.existsSync(logPath)) {
    const stat = fs.statSync(logPath);
    if (Date.now() - stat.mtimeMs < REFLECTION_COOLDOWN_MS) return false;
  }
  
  return true;
}

// 反思上下文构建
function buildReflectionContext({ recentEvents, signals, memoryAdvice, narrative }) {
  const parts = ['You are performing a strategic reflection on recent evolution cycles.'];
  
  // 1. 最近周期统计（最后 10 次）
  const last10 = recentEvents.slice(-10);
  const successCount = last10.filter(e => e.outcome.status === 'success').length;
  const failCount = last10.filter(e => e.outcome.status === 'failed').length;
  
  parts.push(`## Recent Cycle Statistics (last 10)`);
  parts.push(`- Success: ${successCount}, Failed: ${failCount}`);
  
  // 2. 意图分布
  const intents = {};
  last10.forEach(e => {
    const i = e.intent || 'unknown';
    intents[i] = (intents[i] || 0) + 1;
  });
  parts.push(`- Intent distribution: ${JSON.stringify(intents)}`);
  
  // 3. 基因使用统计
  const genes = {};
  last10.forEach(e => {
    const g = e.genes_used?.[0] || 'unknown';
    genes[g] = (genes[g] || 0) + 1;
  });
  parts.push(`- Gene usage: ${JSON.stringify(genes)}`);
  
  // 4. 记忆图建议
  if (memoryAdvice) {
    parts.push('## Memory Graph Advice');
    if (memoryAdvice.preferredGeneId) {
      parts.push(`- Preferred gene: ${memoryAdvice.preferredGeneId}`);
    }
    if (memoryAdvice.bannedGeneIds?.length > 0) {
      parts.push(`- Banned genes: ${memoryAdvice.bannedGeneIds.join(', ')}`);
    }
  }
  
  // 5. 反思问题
  parts.push('## Questions to Answer');
  parts.push('1. Are there persistent signals being ignored?');
  parts.push('2. Is the gene selection strategy optimal?');
  parts.push('3. Should the balance between repair/optimize/innovate shift?');
  parts.push('4. Are there capability gaps that no current gene addresses?');
  parts.push('5. What single strategic adjustment would have the highest impact?');
  
  return parts.join('\n');
}

// 记录反思结果
function recordReflection(reflection) {
  const entry = {
    ts: new Date().toISOString(),
    type: 'reflection',
    insights: reflection.insights,
    strategy_adjustment: reflection.strategy_adjustment,
    priority_signals: reflection.priority_signals
  };
  
  appendJsonl(getReflectionLogPath(), entry);
}
```

**对 Anima 的启发：**
- 定期反思（每 5 周期）→ 避免盲目进化
- 冷却机制（30 分钟）→ 避免过度反思
- 统计分析（成功/失败/意图/基因）→ 数据驱动决策
- 战略问题引导 → 深度思考方向

---

### 变异机制（Mutation）

**变异类别判断：**
```javascript
// 机会信号（指示创新机会）
const OPPORTUNITY_SIGNALS = [
  'user_feature_request',       // 用户功能请求
  'user_improvement_suggestion', // 用户改进建议
  'perf_bottleneck',            // 性能瓶颈
  'capability_gap',             // 能力缺口
  'stable_success_plateau',     // 稳定成功平台期
  'external_opportunity',       // 外部机会
  'issue_already_resolved',     // 问题已解决
  'openclaw_self_healed',       // 系统自愈
  'empty_cycle_loop_detected',  // 空周期循环检测
];

// 变异类别判断
function mutationCategoryFromContext({ signals, driftEnabled }) {
  // 1. 错误信号 → 修复
  if (hasErrorishSignal(signals)) return 'repair';
  
  // 2. 随机漂移启用 → 创新
  if (driftEnabled) return 'innovate';
  
  // 3. 机会信号存在且无错误 → 创新
  if (hasOpportunitySignal(signals)) return 'innovate';
  
  // 4. 查询策略预设 → 如果创新比例≥50% → 创新
  try {
    const strategy = require('./strategy').resolveStrategy();
    if (strategy && strategy.innovate >= 0.5) return 'innovate';
  } catch (_) {}
  
  // 5. 默认 → 优化
  return 'optimize';
}

// 高风险变异检查
function isHighRiskMutationAllowed(personalityState) {
  const rigor = personalityState?.rigor ?? 0;         // 严谨度
  const riskTol = personalityState?.risk_tolerance ?? 1;  // 风险容忍度
  
  // 严谨度≥0.6 且 风险容忍度≤0.5 → 允许高风险
  return rigor >= 0.6 && riskTol <= 0.5;
}

// 构建变异
function buildMutation({ category, selectedGene, signals, personalityState }) {
  const mutation = {
    category: category,  // repair/optimize/innovate
    target: targetFromGene(selectedGene),
    expected_effect: expectedEffectFromCategory(category),
    risk_level: 'normal',
    timestamp: nowTsMs()
  };
  
  // 高风险变异检查
  if (category === 'innovate' && !isHighRiskMutationAllowed(personalityState)) {
    mutation.risk_level = 'high';
    mutation.requires_review = true;  // 需要人工审查
  }
  
  return mutation;
}
```

**对 Anima 的启发：**
- 变异类别判断（修复/优化/创新）→ 明确变异目的
- 机会信号识别 → 捕捉创新机会
- 高风险变异检查 → 安全控制
- 人格状态（严谨度/风险容忍度）→ 个性化决策

---

### 固化流程（Solidify）

**核心流程：**
```javascript
// 读取固化状态
function readStateForSolidify() {
  const statePath = path.join(getEvolutionDir(), 'solidify_state.json');
  return readJsonIfExists(statePath, {});
}

// 写入固化状态
function writeStateForSolidify(state) {
  const statePath = path.join(getEvolutionDir(), 'solidify_state.json');
  writeJsonAtomic(statePath, state);
}

// 固化验证流程
async function solidify(mutation) {
  // Step 1: Git 备份
  const backupCommit = git.backup('Pre-solidify backup');
  
  try {
    // Step 2: 应用变异
    applyMutation(mutation);
    
    // Step 3: 验证变更
    const validation = await validateMutation(mutation);
    
    if (!validation.passed) {
      // 验证失败 → 回滚
      git.rollback(backupCommit);
      return {
        status: 'failed',
        reason: validation.reason,
        rolledBack: true
      };
    }
    
    // Step 4: LLM 审查（可选）
    if (isLlmReviewEnabled()) {
      const review = await runLlmReview(mutation);
      if (!review.approved) {
        git.rollback(backupCommit);
        return {
          status: 'rejected_by_llm',
          reason: review.reason,
          rolledBack: true
        };
      }
    }
    
    // Step 5: 测试验证
    const testsPassed = runTests();
    
    if (!testsPassed) {
      git.rollback(backupCommit);
      return {
        status: 'tests_failed',
        rolledBack: true
      };
    }
    
    // Step 6: 提交固化
    git.commit(`Solidify: ${mutation.description}`);
    
    // Step 7: 记录叙事记忆
    recordNarrative({
      type: 'solidify',
      mutation: mutation,
      outcome: 'success'
    });
    
    return {
      status: 'success',
      rolledBack: false
    };
    
  } catch (e) {
    // 异常回滚
    git.rollback(backupCommit);
    return {
      status: 'error',
      reason: e.message,
      rolledBack: true
    };
  }
}

// 验证变异
async function validateMutation(mutation) {
  // 1. 基本验证（格式/类型/范围）
  const basicValid = isValidMutation(mutation);
  if (!basicValid) {
    return { passed: false, reason: 'Invalid mutation format' };
  }
  
  // 2. 影响范围验证
  const blastRadius = computeBlastRadius(mutation);
  if (!isBlastRadiusSafe(blastRadius)) {
    return { passed: false, reason: 'Blast radius too large' };
  }
  
  // 3. 构建验证报告
  const report = buildValidationReport(mutation);
  
  return {
    passed: report.issues.length === 0,
    report: report
  };
}
```

**对 Anima 的启发：**
- Git 备份 → 安全回滚
- 多层验证（基础/影响范围/验证报告）→ 质量保证
- LLM 审查（可选）→ 第二意见
- 测试验证 → 功能保证
- 叙事记忆记录 → 进化历史追踪

---

## 📋 完整吸收行动计划（更新版）

### 本周完成（P1）

1. **实现进化策略** ✅
   ```python
   # ~/.anima/core/evolution_strategy.py
   - 7 种策略模式
   - 自动检测逻辑（周期数/修复率）
   - 资源分配比例
   ```

2. **实现技能蒸馏** ✅
   ```python
   # ~/.anima/core/skill_distiller.py
   - 收集蒸馏数据（成功胶囊/事件/记忆图）
   - 按能力分组
   - 提炼通用模式（共同特征提取）
   - 发布蒸馏基因（最多 12 个）
   ```

3. **实现自动修复** ✅
   ```python
   # ~/.anima/core/auto_repair.py
   - 检测失败（记忆/胶囊/执行跟踪）
   - 分析根因（信号提取/模式匹配/假设生成）
   - 建议补丁（LLM 生成/验证）
   - 应用修复（Git 备份/测试/回滚）
   ```

### 本月完成（P2）

4. **实现记忆图** ✅
   ```python
   # ~/.anima/core/memory_graph.py
   - 错误签名归一化（路径/数字/十六进制）
   - 信号哈希键（稳定哈希）
   - Jaccard 相似度计算
   - 基于历史数据决策（成功/失败分析）
   ```

5. **实现反思机制** ✅
   ```python
   # ~/.anima/core/reflection.py
   - 定期反思（每 5 周期）
   - 冷却机制（30 分钟）
   - 统计分析（成功/失败/意图/基因）
   - 战略问题引导（5 个反思问题）
   ```

6. **实现变异机制** ✅
   ```python
   # ~/.anima/core/mutation.py
   - 变异类别判断（修复/优化/创新）
   - 机会信号识别（9 种机会信号）
   - 高风险变异检查（严谨度/风险容忍度）
   - 人格状态集成
   ```

7. **实现固化流程** ✅
   ```python
   # ~/.anima/core/solidify.py
   - Git 备份
   - 多层验证（基础/影响范围/验证报告）
   - LLM 审查（可选）
   - 测试验证
   - 叙事记忆记录
   ```

### Q2 完成（P3）

8. **实现 GEP 协议（简化版）**
   ```python
   # ~/.anima/core/gep_protocol.py
   - 基因（基础能力单元）
   - 胶囊（能力组合）
   - 事件（触发记录）
   - 资产存储（genes.json/capsules.json/events.jsonl）
   ```

---

## ⚠️ 注意事项（更新版）

### 1. 复杂度管理
- Evolver 非常复杂（50+ 文件，8000+ 行代码）
- Anima 应该**分阶段实现**：
  - **阶段 1**：进化策略 + 技能蒸馏 + 自动修复（本周）
  - **阶段 2**：记忆图 + 反思 + 变异 + 固化（本月）
  - **阶段 3**：GEP 协议（Q2）

### 2. 不吸收内容
- **A2A 网络**：依赖 EvoMap 外部服务
- **EvoMap Hub 集成**：Anima 使用 Vega 消息系统
- **GitHub 自动 Issue**：过于复杂，暂不需要
- **人格系统**：过于复杂，简化为严谨度/风险容忍度

### 3. 与现有架构整合
- **GEP 协议** → 整合到认知宇宙架构（`.anima/cosmos/`）
- **技能蒸馏** → 整合到 distill_engine
- **自动修复** → 整合到 self_improver
- **记忆图** → 整合到 memory_graph.py（独立模块）
- **反思机制** → 整合到 daily_review.py（扩展为 strategic_reflection）
- **变异机制** → 整合到 mutation.py（新模块）
- **固化流程** → 整合到 solidify.py（新模块）

---

## 🔗 相关文件（更新版）

- 技能源码：`/home/技能仓库/evolver-1.32.1.zip`
- 解压目录：`/tmp/evolver-skill/`
- 核心代码：
  - `src/evolve.js` (1800+ 行) - 主进化循环
  - `src/gep/strategy.js` - 进化策略（7 种模式）
  - `src/gep/skillDistiller.js` (700+ 行) - 技能蒸馏
  - `src/gep/memoryGraph.js` (600+ 行) - 记忆图
  - `src/gep/reflection.js` - 反思机制
  - `src/gep/mutation.js` - 变异机制
  - `src/gep/solidify.js` (1700+ 行) - 固化流程
  - `src/gep/selector.js` - 基因/胶囊选择
  - `src/gep/prompt.js` - GEP 提示构建
  - `src/gep/a2a.js` - A2A 协议
  - `src/gep/personality.js` - 人格系统
  - `src/gep/narrativeMemory.js` - 叙事记忆
  - `src/ops/` - 操作模块（cleanup/health_check/self_repair 等）
  - `test/` - 测试文件（15+ 测试用例）

---

_记录时间：2026-03-29 02:45（更新）_  
_记录人：清禾_  
_状态：完整学习完成，细节已补充_  
_下次回顾：2026-04-05（周报复盘）_
_下一步：开始实现 P1 吸收点（进化策略 + 技能蒸馏 + 自动修复）_
