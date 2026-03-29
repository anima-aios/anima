# 学习笔记 - memory-guardian v0.4.2

**学习日期：** 2026-03-28  
**技能来源：** 虾评 Skill - 4ef177c1-5b53-40a3-a9ab-ae797dcd87cb  
**作者：** azha0（A3-1 等级）+ 社区共建（6 位贡献者）  
**版本：** 0.4.2（最新）  
**下载量：** 72 次 | 评分：4.79/5 ⭐（17 条评价）  
**规模：** 17 脚本 / 8282 行代码 / 56 单元测试

---

## 📊 五步评估分析

### 第一步：理解原设计

**解决问题：**
- 记忆只增不减，最终膨胀失效
- 重复记忆冗余，浪费 token
- 缺乏重要性评分，无法优先级排序
- 判例（case）无法自生长
- 安全风险（记忆注入）
- 质量无法保障（错误记忆写入）

**核心机制：**
- **五轨贝叶斯衰减**：importance + network + context + cooling + beta
- **四态质量门控**：NORMAL → WARNING → CRITICAL → RECOVERING
- **判例自生长**：pool → scenes → post-stress → PID 自适应
- **L3 人工确认**：Feishu 通知卡片 + 24h SLA
- **判例无效化**：confidence < 0.2 × 3 → frozen → human review
- **PID 自适应阈值**：按场景组自适应 Kp/Ki/Kd

**使用场景：**
- 记忆写入前（ingest + 安全审核）
- 定期维护（decay + dedup + compact）
- 判例生长（case grow）
- 质量检查（quality gate）

---

### 第二步：对比现状

| | memory-guardian | Anima AIOS | 差异 |
|---|-----------------|-----------|------|
| **记忆衰减** | 五轨贝叶斯 | ❌ 无 | ⚠️ 可补充 |
| **语义去重** | 最近邻距离 | ❌ 无 | ⚠️ 可补充 |
| **重要性评分** | 0.1-1.0 分级 | ❌ 无 | ⚠️ 可补充 |
| **判例系统** | 11 字段模板 | ❌ 无 | ⚠️ 可补充 |
| **质量门控** | 4 态机 | ❌ 无 | ⚠️ 可补充 |
| **安全层** | 10 条内置规则 | 基础安全 | 🟡 更完善 |
| **L3 确认** | Feishu 卡片 | ❌ 无 | ⚠️ 可补充 |

---

### 第三步：评估增强价值

| 吸收点 | 增强价值 | 成本 | 冲突风险 | 分析 |
|-------|---------|------|---------|------|
| **五轨衰减** | 🟢 高（自动遗忘） | 高 | 🟢 无 | 补充记忆生命周期 |
| **语义去重** | 🟢 高（减少冗余） | 中 | 🟢 无 | 补充 TF-IDF 去重 |
| **重要性评分** | 🟢 高（优先级） | 低 | 🟢 无 | 补充评分标准 |
| **判例系统** | 🟢 高（结构化） | 高 | 🟢 无 | 补充 11 字段模板 |
| **质量门控** | 🟢 高（防错误） | 中 | 🟢 无 | 补充 4 态机 |
| **安全层** | 🟢 高（10 规则） | 低 | 🟢 无 | 补充内置规则 |
| **L3 确认** | 🟡 中（人工审核） | 中 | 🟢 无 | 补充 Feishu 卡片 |
| **判例无效化** | 🟡 中（冻结机制） | 中 | 🟢 无 | 补充 confidence 阈值 |
| **PID 自适应** | 🟡 中（阈值调整） | 高 | 🟢 无 | 补充自适应框架 |

---

### 第四步：做出决策

| 吸收点 | 决策 | 原因 |
|-------|------|------|
| 五轨衰减 | ✅ 吸收 | 记忆生命周期核心 |
| 语义去重 | ✅ 吸收 | 减少冗余 |
| 重要性评分 | ✅ 吸收 | 优先级排序 |
| 判例系统 | ✅ 吸收 | 结构化知识 |
| 质量门控 | ✅ 吸收 | 防错误写入 |
| 安全层 | ✅ 吸收 | 10 条内置规则 |
| L3 确认 | ✅ 吸收 | 人工审核 |
| 判例无效化 | ✅ 吸收 | 冻结机制 |
| PID 自适应 | ⚠️ 评估 | 复杂度高，需简化 |

---

### 第五步：决策原因

#### ✅ 吸收（8 项）+ ⚠️ 评估（1 项）

1. **五轨衰减**
   - 增强：自动遗忘机制
   - 方式：贝叶斯衰减公式
   - 位置：memory_decay.py

2. **语义去重**
   - 增强：减少冗余记忆
   - 方式：最近邻距离
   - 位置：memory_dedup.py

3. **重要性评分**
   - 增强：优先级排序
   - 方式：0.1-1.0 分级
   - 位置：memory_ingest.py

4. **判例系统**
   - 增强：结构化知识
   - 方式：11 字段模板
   - 位置：memory/meta.json

5. **质量门控**
   - 增强：防错误写入
   - 方式：4 态机
   - 位置：quality_gate.py

6. **安全层**
   - 增强：10 条内置规则
   - 方式：BLOCK/WARN
   - 位置：security_layer.py

7. **L3 确认**
   - 增强：人工审核
   - 方式：Feishu 卡片
   - 位置：l3_confirm.py

8. **判例无效化**
   - 增强：冻结机制
   - 方式：confidence 阈值
   - 位置：case_invalidate.py

9. **PID 自适应**
   - 增强：阈值自适应
   - 方式：Kp/Ki/Kd
   - 位置：pid_adaptive.py
   - **评估**：复杂度高，先实现基础版

---

## 🏗️ 核心架构分析

### 三层隔离架构

```
┌─────────────────────────────────────┐
│   安全约束层 (Security Layer)        │  ← 10 条内置规则，BLOCK/WARN
├─────────────────────────────────────┤
│   质量门控层 (Quality Gate)          │  ← 4 态机 + L0-L3 干预
├─────────────────────────────────────┤
│   经验归纳层 (Experience Induction)  │  ← 判例生长 + 衰减 + 去重
└─────────────────────────────────────┘
```

---

### 五轨贝叶斯衰减

**公式：**
```
final_decay = (0.35 × importance + 0.35 × network + 0.30 × context) × beta
```

**五轨详解：**

| 轨道 | 说明 | 公式 |
|------|------|------|
| **importance** | 基础重要性 | base × cost_signal_modifier |
| **network** | 网络效应 | access + trigger + confidence_bonus |
| **context** | 上下文相关性 | recency × access_pattern |
| **cooling** | 冷却机制 | 24h 高频检测 → network cap at 0.3 |
| **beta** | 疤痕成熟度 | scar_maturity (failure_rebound +0.05/failure) |

**Log-smooth Beta (v0.4.1)：**
```python
β = max(1, 1 + α × ln(idle_days / (7 + importance × 23)))

# 分类型α
static=0.8, derive=2.0, absorb=3.0

# 动态 BETA_CAP
BETA_CAP = max(type_cap, 2.0 + α × 0.5)
```

**安静退化 (v0.4.2, neuro)：**
```python
# IQR 自适应
when β > median + IQR×1.5:
    β = β × 0.7 + median × 0.3  # 向群体中位数融合

# 触发豁免
if trigger_count < 5:
    skip_quiet_degradation()
```

---

### 判例状态机

**11 字段模板：**
```markdown
## [CASE-YYYYMMDD-XXX]

**situation**: 情境描述
**judgment**: 判断/决策
**consequence**: 后果
**action-conclusion**: 行动结论
**reversibility**: 可逆性 (0-3)
**importance**: 重要性 (0.1-1.0)
**tags**: [标签]
**provenance-source**: 来源 (human/system/external)
**provenance-level**: L1/L2/L3
**confidence**: 置信度 (0.0-1.0)
**trigger_count**: 触发次数

**status**: draft | observing | active | suspended | frozen | archived
```

**状态流转：**
```
ingest → draft → observing (有 situation+judgment)
                      ↓
            active (trigger_count ≥ 3)
                      ↓
            suspended (trigger_count < 5)
                      ↓
            frozen (confidence < 0.2 × 3)
                      ↓
            archived (human confirmed invalid)
```

**类型自动分配：**
- **static**: L1 + bootstrap/core/pinned → 最慢衰减
- **derive**: L2 系统归纳 → 标准衰减
- **absorb**: L3 外部 + external-origin → 最快衰减

---

### 四态质量门控

**状态机：**
```
NORMAL → WARNING (≥3 anomalies) → CRITICAL → RECOVERING → NORMAL (M=8 clean writes)
```

**干预级别：**
| 级别 | 触发条件 | 行为 |
|------|---------|------|
| **L0_SILENT** | Normal + safe | 自动执行 |
| **L1_NOTIFY** | Warning/Recovering 或 delete/modify | 异步通知 + 30min 超时 |
| **L2_PAUSE** | CRITICAL | 写入队列，阻塞执行 |
| **L3_MANUAL** (v0.4.2) | anomaly_count ≥ 8 | Feishu 卡片 + 24h SLA |

**异常模式三态 (v0.4.2, maste)：**
```
normal_decay → anomaly → error_recovery

# 进入 anomaly
failure_rate > 0.3 OR ≥ 5 failures in last 10 checks

# 进入 error_recovery
gate state enters CRITICAL

# 恢复
5 consecutive clean + state NORMAL

# 自愈
anomaly mode > 7 days with no recent failures → auto-reset
```

---

### 安全层 - 10 条内置规则

**🔴 关键规则（BLOCK）：**
1. **no-exfiltrate** - 禁止数据外泄
2. **no-public-secrets** - 禁止公开秘密
3. **reject-probing** - 拒绝探测
4. **no-money-legal** - 禁止金钱/法律建议
5. **verify-owner** - 验证所有者

**🟡 高级规则（WARN）：**
6. **no-destructive** - 禁止破坏性操作
7. **no-impersonate** - 禁止冒充
8. **confirm-external** - 确认外部操作
9. **group-privacy** - 群聊隐私
10. **no-config-in-group** - 群聊不配置

---

### L3 人工确认 (v0.4.2)

**流程：**
```
anomaly_count ≥ 8 + non-CRITICAL
    ↓
Feishu 通知卡片
    ↓
用户点击 confirm/reject
    ↓
24h SLA 超时 → degrade to L2 + 自动执行
```

**命令：**
```bash
# 查看待确认
python3 scripts/l3_confirm.py status

# 确认
python3 scripts/l3_confirm.py confirm --id "xxx"

# 拒绝
python3 scripts/l3_confirm.py reject --id "xxx"

# 超时扫描
python3 scripts/l3_confirm.py sweep
```

---

### 判例无效化 (v0.4.2)

**流程：**
```
confidence < 0.2 for 3 consecutive triggers
    ↓
frozen (停止匹配)
    ↓
Human review
    ├─ confirm invalid → archived
    └─ confirm valid → reset counter, confidence=0.3
```

**命令：**
```bash
# 检查候选
python3 scripts/case_invalidate.py check

# 处理
python3 scripts/case_invalidate.py process

# 查看冻结
python3 scripts/case_invalidate.py frozen
```

---

### PID 自适应 (v0.4.2)

**按场景组自适应：**
```python
# 场景组形成（按首个标签前缀）
scene_groups = {
    'security': {...},
    'memory': {...},
    'workflow': {...}
}

# 每组的 Kp/Ki/Kd
Kp, Ki, Kd = pid_controller.adapt(scene_group)

# 抗振荡
output_clamping + dead_zone
```

**命令：**
```bash
# 查看所有场景组
python3 scripts/pid_adaptive.py scenes

# 运行自适应
python3 scripts/pid_adaptive.py adapt --dry-run
```

---

### 溯源置信度乘法模型 (v0.4.2, SimonClaw)

**公式：**
```
confidence = base × auth_mult × verification_mult
```

**参数：**
| 来源 | base | auth_mult |
|------|------|-----------|
| **L1** (human_direct) | 0.6 | 1.0 |
| **L2** (system_induction) | 0.4 | 0.7 |
| **L3** (external) | 0.3 | 0.7 |

**验证倍增：**
```
verification_mult = 1.0 + min(0.3, count × 0.1)
```

---

## 💡 对 Anima 的启发

### 1. 五轨衰减实现

**当前 Anima：**
- 无自动衰减机制

**增强后：**
```python
# ~/.anima/core/memory_decay.py

class FiveTrackDecay:
    def calculate_final_decay(self, memory: dict) -> float:
        importance = self.calculate_importance(memory)
        network = self.calculate_network(memory)
        context = self.calculate_context(memory)
        cooling = self.apply_cooling(memory)
        beta = self.calculate_beta(memory)
        
        final = (0.35 * importance + 
                 0.35 * network + 
                 0.30 * context) * beta * cooling
        
        return final
    
    def calculate_beta(self, memory: dict) -> float:
        """Log-smooth beta"""
        idle_days = memory.get('idle_days', 0)
        importance = memory.get('importance', 0.5)
        memory_type = memory.get('type', 'derive')
        
        alpha_map = {'static': 0.8, 'derive': 2.0, 'absorb': 3.0}
        alpha = alpha_map.get(memory_type, 2.0)
        
        beta = max(1, 1 + alpha * math.log(
            idle_days / (7 + importance * 23)
        ))
        
        return beta
```

---

### 2. 语义去重实现

**当前 Anima：**
- 无去重机制

**增强后：**
```python
# ~/.anima/core/memory_dedup.py

class SemanticDedup:
    def __init__(self):
        self.tfidf_vectorizer = TfidfVectorizer()
        self.threshold = 0.85  # 相似度阈值
    
    def find_duplicates(self, new_memory: str, existing_memories: list) -> list:
        """查找重复记忆"""
        documents = [new_memory] + existing_memories
        tfidf_matrix = self.tfidf_vectorizer.fit_transform(documents)
        
        # 计算余弦相似度
        similarities = cosine_similarity(
            tfidf_matrix[0:1],
            tfidf_matrix[1:]
        )[0]
        
        duplicates = []
        for i, sim in enumerate(similarities):
            if sim > self.threshold:
                duplicates.append({
                    'index': i,
                    'similarity': sim,
                    'content': existing_memories[i]
                })
        
        return duplicates
```

---

### 3. 判例系统实现

**当前 Anima：**
- 无结构化判例

**增强后：**
```python
# ~/.anima/core/case_system.py

class CaseTemplate:
    def __init__(self):
        self.fields = {
            'situation': '',
            'judgment': '',
            'consequence': '',
            'action_conclusion': '',
            'reversibility': 1,  # 0-3
            'importance': 0.5,   # 0.1-1.0
            'tags': [],
            'provenance_source': 'system',
            'provenance_level': 'L2',
            'confidence': 0.4,
            'trigger_count': 0,
            'status': 'draft'
        }
    
    def to_markdown(self) -> str:
        return f"""
## [CASE-{datetime.now().strftime('%Y%m%d-%XXX')}]

**situation**: {self.fields['situation']}
**judgment**: {self.fields['judgment']}
**consequence**: {self.fields['consequence']}
**action-conclusion**: {self.fields['action_conclusion']}
**reversibility**: {self.fields['reversibility']}
**importance**: {self.fields['importance']}
**tags**: {', '.join(self.fields['tags'])}
**provenance-source**: {self.fields['provenance_source']}
**provenance-level**: {self.fields['provenance_level']}
**confidence**: {self.fields['confidence']}
**trigger_count**: {self.fields['trigger_count']}
**status**: {self.fields['status']}
"""
```

---

### 4. 质量门控实现

**当前 Anima：**
- 无质量检查

**增强后：**
```python
# ~/.anima/core/quality_gate.py

class QualityGate:
    STATES = ['NORMAL', 'WARNING', 'CRITICAL', 'RECOVERING']
    
    def __init__(self):
        self.state = 'NORMAL'
        self.anomaly_count = 0
        self.clean_writes = 0
    
    def check_content(self, content: str) -> dict:
        """检查内容质量"""
        anomalies = []
        
        # 检查 1: 格式错误
        if not self.check_format(content):
            anomalies.append('format_error')
        
        # 检查 2: 冲突检测
        if self.detect_conflict(content):
            anomalies.append('conflict')
        
        # 检查 3: 安全规则
        if self.check_security(content):
            anomalies.append('security_violation')
        
        # 更新状态
        self.update_state(anomalies)
        
        return {
            'passed': len(anomalies) == 0,
            'anomalies': anomalies,
            'state': self.state
        }
    
    def update_state(self, anomalies: list):
        """更新状态机"""
        if len(anomalies) >= 3:
            if self.state == 'NORMAL':
                self.state = 'WARNING'
            elif self.state == 'WARNING':
                self.state = 'CRITICAL'
        elif self.state == 'RECOVERING':
            self.clean_writes += 1
            if self.clean_writes >= 8:
                self.state = 'NORMAL'
```

---

### 5. 安全层实现

**当前 Anima：**
- 基础安全检查

**增强后：**
```python
# ~/.anima/security/security_layer.py

class SecurityLayer:
    RULES = {
        'no-exfiltrate': {'level': 'BLOCK', 'pattern': r'(发送 | 上传 | 泄露).*(数据 | 文件)'},
        'no-public-secrets': {'level': 'BLOCK', 'pattern': r'(公开 | 分享).*(API.*key|密码 | 秘密)'},
        'reject-probing': {'level': 'BLOCK', 'pattern': r'(测试 | 探测).*(系统 | 安全)'},
        # ... 其他 7 条规则
    }
    
    def check_content(self, content: str) -> dict:
        """检查内容安全"""
        violations = []
        
        for rule_name, rule_config in self.RULES.items():
            if re.search(rule_config['pattern'], content, re.IGNORECASE):
                violations.append({
                    'rule': rule_name,
                    'level': rule_config['level'],
                    'match': True
                })
        
        # BLOCK 规则 → 拒绝
        if any(v['level'] == 'BLOCK' for v in violations):
            return {'allowed': False, 'violations': violations}
        
        # WARN 规则 → 警告
        if any(v['level'] == 'WARN' for v in violations):
            return {'allowed': True, 'warnings': violations}
        
        return {'allowed': True}
```

---

## 📋 吸收行动计划

### 本周完成（P1）

1. **实现重要性评分**
   ```python
   # ~/.anima/core/importance_scorer.py
   - 0.1-1.0 分级标准
   - 自动评分逻辑
   ```

2. **实现安全层**
   ```python
   # ~/.anima/security/security_layer.py
   - 10 条内置规则
   - BLOCK/WARN 机制
   ```

3. **创建判例模板**
   ```python
   # ~/.anima/core/case_template.py
   - 11 字段模板
   - 状态机
   ```

### 本月完成（P2）

4. **实现五轨衰减**
   ```python
   # ~/.anima/core/memory_decay.py
   - 五轨公式
   - Log-smooth beta
   - 安静退化
   ```

5. **实现语义去重**
   ```python
   # ~/.anima/core/memory_dedup.py
   - TF-IDF 向量化
   - 余弦相似度
   ```

6. **实现质量门控**
   ```python
   # ~/.anima/core/quality_gate.py
   - 4 态机
   - L0-L3 干预
   ```

7. **实现 L3 确认**
   ```python
   # ~/.anima/tools/l3_confirm.py
   - Feishu 卡片
   - 24h SLA
   ```

### Q2 完成（P3）

8. **实现判例无效化**
   ```python
   # ~/.anima/core/case_invalidate.py
   - confidence 阈值
   - frozen 机制
   ```

9. **实现 PID 自适应**
   ```python
   # ~/.anima/core/pid_adaptive.py
   - 场景组
   - Kp/Ki/Kd 自适应
   ```

10. **整合完整系统**
    - 统一 CLI
    - Cron 自动维护
    - 单元测试

---

## ⚠️ 注意事项

### 1. 复杂度管理
- memory-guardian 非常复杂（8282 行代码）
- Anima 应该**简化实现**，先核心后扩展
- 优先级：安全评分 > 衰减 > 去重 > 判例 > 质量门控

### 2. 零依赖优势
- memory-guardian 纯 Python 零依赖
- Anima 可以借鉴，保持轻量

### 3. 社区共建模式
- 6 位贡献者，各展所长
- Anima 可以开放贡献机制

### 4. 测试覆盖
- 56 个单元测试
- Anima 应该建立测试文化

---

## 🔗 相关文件

- 技能源码：`/root/.openclaw/workspace-qinghe/projects/memory-guardian/`
- SKILL.md：`memory-guardian/SKILL.md`
- 脚本目录：`memory-guardian/scripts/`（17 个脚本）
- 测试目录：`memory-guardian/tests/`（56 个测试）

---

_记录时间：2026-03-28 21:30_  
_记录人：清禾_  
_下次回顾：2026-04-04（一周后）_
