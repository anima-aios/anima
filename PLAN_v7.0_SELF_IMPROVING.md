# v7.0 Self-Improving 开发计划

**创建日期：** 2026-03-27  
**提案人：** 清禾 + liruoZhou  
**优先级：** P0（核心能力）
**最后更新：** 2026-03-28（加入"认知宇宙"架构）

---

## 🎯 目标

为 Anima 添加 **Hook 系统 + Self-Improving 能力**，实现从"被动执行"到"主动进化"的跨越。

### 🌌 核心设计理念（2026-03-28 更新）

**灵感来源：** `self-improving-agent` 开源项目

**核心架构：**
```
日常学习 (v6.2.4-v6.4.0)
    ↓
.anima/learnings/          # 原始学习日志（标准化格式）
    ↓
.anima/cosmos/             # 认知宇宙（公共知识库）
├── patterns/              # 通用模式（跨 Agent）
├── skills/                # 可复用技能
├── best_practices/        # 最佳实践
└── anti_patterns/         # 避坑指南

7 系列进化 (v7.0.0)
    ↓
从认知宇宙提取 → 角色相关 → 生成/更新
├── SOUL.md               # 行为模式
├── AGENTS.md             # 工作流程
├── TOOLS.md              # 工具技巧
└── skills/               # 新技能创建
```

**关键优势：**
1. **解耦学习与进化** - 学习频繁，进化稳定
2. **跨 Agent 共享** - Vega 同步认知宇宙
3. **可追溯进化链** - 每个进化都可追溯到原始学习
4. **角色隔离 + 共享** - shared/ + {agent_name}/ 分离

---

## 📋 版本规划（认知宇宙架构）

### 方案 A：快速迭代（推荐 ✅）

| 版本 | 内容 | 时间 | 风险 | 认知宇宙进度 |
|------|------|------|------|-------------|
| **v6.2.4** | Hook 基础设施 + 学习日志格式 | 3 天内 | 低 | 📋 建立 `.anima/learnings/` |
| **v6.3.0** | Self-Improving 模块 + 每日回顾 | 1 周内 | 中 | 🏗️ 建立 `.anima/cosmos/` 骨架 |
| **v6.4.0** | LLM 驱动改进建议 + 一键应用 | 2 周内 | 中 | 📦 开始填充 patterns/ |
| **v6.5.x** | 认知宇宙架构完善 | 2 周内 | 中 | ✅ 完整 cosmos 结构 |
| **v6.6.x** | 跨 Agent 知识同步（Vega） | 2 周内 | 中 | 🔄 Vega 同步 cosmos |
| **v7.0.0** | 完整自迭代（从 cosmos 进化） | 4 周内 | 高 | 🚀 从 cosmos 生成角色文件 |

### 方案 B：大版本发布

| 版本 | 内容 | 时间 | 风险 |
|------|------|------|------|
| **v6.2.4** | 文档/小修复 | - | - |
| **v7.0.0** | Hook + Self-Improving 全套 | 3-4 周 | 高 |

**推荐方案 A**：快速验证，小步迭代，降低风险。

---

## 🌌 认知宇宙详细设计

### 目录结构

```bash
.anima/cosmos/
├── README.md                    # 认知宇宙索引
├── patterns/                    # 通用模式
│   ├── coding/                  # 编码模式
│   │   ├── code_review_checklist.md
│   │   ├── sed_safety_pattern.md
│   │   └── type_safety_pattern.md
│   ├── workflow/                # 工作流模式
│   │   ├── bugfix_flow.md
│   │   ├── release_flow.md
│   │   └── daily_report_flow.md
│   └── communication/           # 沟通模式
│       ├── cr_request_template.md
│       └── handoff_pattern.md
├── skills/                      # 可复用技能
│   ├── skill_template.md        # 技能模板
│   ├── extracted/               # 已提取技能
│   │   ├── bugfix-flow.md
│   │   └── memory-sync.md
│   └── candidates/              # 待提取候选
├── best_practices/              # 最佳实践
│   ├── qinghe/                  # 清禾特有
│   ├── liuying/                 # 流萤特有
│   └── shared/                  # 共享
├── anti_patterns/               # 避坑指南
│   ├── v6.1.1_sed_disaster.md   # 教训记录
│   └── config_path_hardcode.md
└── evolution_log/               # 进化日志
    └── v7.0.0_qinghe_update.md
```

### 条目格式（标准化）

```markdown
---
pattern_id: PAT-20260328-001
name: sed 批量替换安全检查
category: coding/safety
created: 2026-03-26
recurrence_count: 2
affected_agents: [清禾]
---

# sed 批量替换安全检查

## 问题描述
批量替换（sed 等）后未做 smoke test，导致语法错误

## 典型案例
v6.1.1 发布时，sed 替换把注释插进函数签名，导致全模块瘫痪

## 解决方案
```bash
# 1. 执行替换
sed -i 's/old/new/g' file.py

# 2. 立即 smoke test
python3 -c "import module"

# 3. 检查空格/缩进
python3 -m py_compile file.py
```

## 相关学习
- LRN-20260326-001: v6.1.1 教训
- LRN-20260328-002: 批量替换规范

## 适用角色
- 清禾 ✅（已集成到 SOUL.md）
- 流萤 ⚠️（待同步）
- 枢衡 ⚠️（待同步）

## 提取状态
- Status: promoted_to_cosmos
- Extracted: 2026-03-28
- Ready for v7.0 evolution: ✅
```

### 学习日志格式（借鉴 self-improving-agent）

```markdown
## [LRN-YYYYMMDD-XXX] category

**Logged**: ISO-8601 timestamp
**Priority**: low | medium | high | critical
**Status**: pending | resolved | promoted | promoted_to_cosmos | promoted_to_skill
**Area**: frontend | backend | infra | tests | docs | config

### Summary
一行描述

### Details
完整上下文

### Suggested Action
具体改进建议

### Metadata
- Source: conversation | error | user_feedback
- Related Files: path/to/file.ext
- Tags: tag1, tag2
- See Also: LRN-20250110-001 (关联条目)
- Pattern-Key: simplify.dead_code (用于去重)
- Recurrence-Count: 1 (重复次数)
- First-Seen: 2025-01-15
- Last-Seen: 2025-01-15
```

---

## 🚀 v6.2.4 详细计划（Hook 基础设施）

### 核心任务

#### P0-1: Hook 系统设计

**文件：** `core/hooks.py`（新建）

```python
class AnimaHooks:
    """Hook 系统核心"""
    
    def __init__(self):
        self.hooks = {
            'pre_execute': [],      # 工具执行前
            'post_execute': [],     # 工具执行后
            'on_error': [],         # 错误发生时
            'on_memory_write': [],  # 记忆写入时
            'on_daily_review': []   # 每日回顾时
        }
    
    def register(self, event: str, callback: callable):
        """注册 Hook 回调"""
        
    def trigger(self, event: str, **kwargs):
        """触发 Hook"""
        
    def unregister(self, event: str, callback: callable):
        """注销 Hook"""
```

**验收标准：**
- [ ] Hook 注册/触发/注销 API 完整
- [ ] 支持多个回调
- [ ] 错误隔离（一个 hook 失败不影响其他）
- [ ] 单元测试通过

---

#### P0-2: 集成到 AnimaTools

**文件：** `anima_tools.py`（修改）

**改动点：**

```python
class AnimaTools:
    def __init__(self):
        self.hooks = AnimaHooks()
        
    def execute_tool(self, tool_name: str, **params):
        # 1. Pre-execute hooks
        self.hooks.trigger('pre_execute', tool=tool_name, params=params)
        
        try:
            # 2. 执行工具
            result = self._run_tool(tool_name, params)
            
            # 3. Post-execute hooks
            self.hooks.trigger('post_execute', tool=tool_name, result=result)
            
            return result
            
        except Exception as e:
            # 4. Error hooks
            self.hooks.trigger('on_error', tool=tool_name, error=e, params=params)
            raise
```

**验收标准：**
- [ ] 所有现有工具调用都经过 hook 系统
- [ ] 向后兼容（无 hook 时行为不变）
- [ ] 性能影响 < 5%

---

#### P0-3: 学习日志模块

**文件：** `core/learning_logger.py`（新建）

```python
class LearningLogger:
    """学习日志记录器"""
    
    def __init__(self):
        self.log_dir = Path("~/.anima/learnings/").expanduser()
        self.log_dir.mkdir(parents=True, exist_ok=True)
    
    def log_failure(self, task: str, error: str, context: dict):
        """记录失败案例"""
        # 写入 learnings/failures/{date}_{task}.md
        
    def log_success(self, task: str, result: dict, context: dict):
        """记录成功案例"""
        # 写入 learnings/successes/{date}_{task}.md
        
    def log_pattern(self, pattern: str, examples: list):
        """记录发现的模式"""
        # 写入 learnings/patterns/{pattern}.md
        
    def get_recent_failures(self, days: int = 7) -> list:
        """获取最近 N 天的失败记录"""
```

**验收标准：**
- [ ] 日志格式标准化（Markdown + JSON）
- [ ] 自动按日期/类型分类存储
- [ ] 支持查询和过滤

---

#### P0-4: Self-Improving 兼容性

**文件：** `anima_tools.py`（修改）

**功能：** 自动检测并同步 `self-improving-agent` 的学习记录

```python
class AnimaTools:
    def sync_self_improving_learnings(self):
        """同步 self-improving 的学习记录到 L2 记忆"""
        learnings_dir = Path("~/.openclaw/skills/self-improving-agent/.learnings/")
        
        if not learnings_dir.exists():
            return  # 用户未安装 self-improving
        
        # 扫描新学习记录
        new_learnings = self._scan_new_learnings(learnings_dir)
        
        # 写入 L2 情景记忆
        for learning in new_learnings:
            self.fact_store.write_fact(
                type="episodic",
                content=learning['content'],
                metadata={
                    'source': 'self-improving',
                    'quality': 'S' if learning['is_high_value'] else 'B'
                }
            )
```

**验收标准：**
- [ ] 未安装 self-improving 时无影响
- [ ] 已安装时自动同步
- [ ] 高价值学习记录正确标记

---

#### P0-5: 文档更新

**文件：** `SKILL.md`, `RELEASE_v6.2.4.md`

**内容：**
- Hook 系统说明
- 学习日志位置
- Self-Improving 兼容性
- 迁移指南（如有）

---

### 时间估算

| 任务 | 预计时间 | 依赖 |
|------|----------|------|
| P0-1: Hook 系统设计 | 4 小时 | - |
| P0-2: 集成到 AnimaTools | 3 小时 | P0-1 |
| P0-3: 学习日志模块 | 4 小时 | - |
| P0-4: Self-Improving 兼容性 | 2 小时 | P0-3 |
| P0-5: 文档更新 | 2 小时 | 全部 |
| 测试 + 修复 | 4 小时 | 全部 |
| **总计** | **19 小时** | - |

**发布周期：** 3 天（可压缩到 2 天）

---

## 🚀 v6.3.0 详细计划（Self-Improving 模块）

### 核心任务

#### P1-1: Self-Improver 核心模块

**文件：** `core/self_improver.py`（新建）

```python
class SelfImprover:
    """自我改进引擎"""
    
    def __init__(self):
        self.logger = LearningLogger()
        self.llm_client = LLMClient()
    
    def analyze_failures(self, days: int = 7) -> list:
        """分析最近 N 天的失败记录，找出模式"""
        
    def generate_improvement(self, failure_log: dict) -> dict:
        """基于失败记录生成改进建议"""
        # 调用 LLM 分析根因
        # 生成具体改进步骤
        
    def create_skill_patch(self, improvement: dict) -> str:
        """生成技能补丁代码"""
        
    def submit_improvement(self, patch: str, description: str):
        """提交改进（需用户确认）"""
```

---

#### P1-2: 每日回顾任务

**文件：** `cron/daily_review.py`（新建）

**功能：** 每天凌晨自动分析昨天的执行记录

```python
def daily_review():
    improver = SelfImprover()
    
    # 分析昨天的失败
    failures = improver.analyze_failures(days=1)
    
    if failures:
        # 生成改进建议
        improvements = [improver.generate_improvement(f) for f in failures]
        
        # 写入每日任务/记忆
        write_daily_review(improvements)
```

---

#### P1-3: 用户交互界面

**文件：** `anima_tools.py`（新增工具）

**新工具：**
- `anima_review_learnings` - 查看学习记录
- `anima_apply_improvement` - 应用改进建议
- `anima_show_improvement_history` - 查看改进历史

---

### 时间估算

| 任务 | 预计时间 | 依赖 |
|------|----------|------|
| P1-1: Self-Improver 核心 | 8 小时 | v6.2.4 |
| P1-2: 每日回顾任务 | 4 小时 | P1-1 |
| P1-3: 用户交互界面 | 4 小时 | P1-1 |
| 测试 + 修复 | 4 小时 | 全部 |
| **总计** | **20 小时** | - |

**发布周期：** 1 周（可与 v6.2.4 并行开发部分模块）

---

## 🚀 v6.4.0 详细计划（LLM 驱动改进）

### 核心任务

#### P2-1: LLM 分析引擎

**功能：** 使用 LLM 深度分析失败模式，生成高质量改进建议

```python
def analyze_with_llm(self, failures: list) -> dict:
    prompt = """
    分析以下失败记录，找出：
    1. 根本原因（Root Cause）
    2. 可复现的模式
    3. 具体改进步骤
    4. 预估影响范围
    
    失败记录：
    {failures_json}
    """
```

---

#### P2-2: 一键应用改进

**功能：** 用户确认后自动应用改进补丁

```python
def apply_improvement_with_confirmation(self, improvement: dict):
    # 1. 显示改进内容
    print(f"建议改进：{improvement['description']}")
    print(f"影响文件：{improvement['files']}")
    print(f"预估风险：{improvement['risk_level']}")
    
    # 2. 用户确认
    if confirm():
        # 3. 应用补丁
        self._apply_patch(improvement['patch'])
        
        # 4. 记录改进历史
        self.log_improvement(improvement)
```

---

### 时间估算

| 任务 | 预计时间 | 依赖 |
|------|----------|------|
| P2-1: LLM 分析引擎 | 6 小时 | v6.3.0 |
| P2-2: 一键应用改进 | 6 小时 | P2-1 |
| 测试 + 修复 | 4 小时 | 全部 |
| **总计** | **16 小时** | - |

**发布周期：** 1 周

---

## 🚀 v7.0.0 详细计划（完整自迭代）

### 核心理念：从认知宇宙进化

**进化流程：**
```
1. 扫描认知宇宙 → 提取与当前角色相关的知识
2. 识别缺口 → 对比当前角色文件 vs 认知宇宙
3. 生成进化方案 → LLM 生成具体修改建议
4. 用户确认 → 显示变更内容，等待批准
5. 应用进化 → 更新 SOUL.md/AGENTS.md/TOOLS.md + 创建技能
6. 记录进化日志 → 可追溯的进化链
```

---

### 核心能力

#### P3-1: 认知宇宙扫描器

**文件：** `core/cosmos_scanner.py`（新建）

```python
class CosmosScanner:
    """从认知宇宙提取角色相关知识"""
    
    def __init__(self):
        self.cosmos_path = Path("~/.anima/cosmos/").expanduser()
    
    def scan_for_role(self, role_name: str) -> list:
        """扫描认知宇宙，提取与角色相关的知识"""
        relevant_patterns = []
        
        for pattern_file in self.cosmos_path.glob("**/*.md"):
            pattern = self._load_pattern(pattern_file)
            
            # 检查是否适用于当前角色
            if role_name in pattern.get("applicable_roles", []):
                relevant_patterns.append(pattern)
                
        return relevant_patterns
    
    def identify_gaps(self, role_name: str, relevant_patterns: list) -> list:
        """识别当前角色文件的缺口"""
        current_files = {
            "SOUL.md": self._load_role_file(role_name, "SOUL.md"),
            "AGENTS.md": self._load_role_file(role_name, "AGENTS.md"),
            "TOOLS.md": self._load_role_file(role_name, "TOOLS.md"),
        }
        
        gaps = []
        for pattern in relevant_patterns:
            target_file = self._classify_target(pattern)
            
            if not self._is_integrated(pattern, current_files[target_file]):
                gaps.append({
                    "pattern": pattern,
                    "target": target_file,
                    "action": "integrate"
                })
                
        return gaps
```

**验收标准：**
- [ ] 正确识别适用角色
- [ ] 准确检测缺口
- [ ] 支持跨 Agent 知识（shared/ + {agent}/）

---

#### P3-2: 进化方案生成器

**文件：** `core/evolution_generator.py`（新建）

```python
class EvolutionGenerator:
    """生成进化方案（用户确认）"""
    
    def __init__(self):
        self.llm_client = LLMClient()
    
    def generate_evolution_plan(self, gaps: list) -> dict:
        """生成进化方案"""
        plan = {
            "SOUL.md": [],
            "AGENTS.md": [],
            "TOOLS.md": [],
            "new_skills": []
        }
        
        for gap in gaps:
            suggestion = self.llm.generate_integration(
                pattern=gap["pattern"],
                target_file=gap["target"]
            )
            plan[gap["target"]].append(suggestion)
            
        return plan
    
    def format_for_user(self, plan: dict) -> str:
        """格式化为用户可读的进化方案"""
        output = []
        output.append("## 🧬 进化方案\n")
        
        for target, changes in plan.items():
            output.append(f"### {target}")
            for change in changes:
                output.append(f"- {change['description']}")
                output.append(f"  ```diff\n  {change['diff']}\n  ```")
                
        return "\n".join(output)
```

**验收标准：**
- [ ] LLM 生成合理的集成建议
- [ ] diff 格式清晰展示变更
- [ ] 支持用户确认/拒绝

---

#### P3-3: 自动代码修改（安全机制）

**文件：** `core/evolution_applier.py`（新建）

```python
class EvolutionApplier:
    """应用进化（带安全机制）"""
    
    def __init__(self):
        self.git_backup = GitBackup()
        self.test_runner = TestRunner()
    
    def apply_with_safety(self, plan: dict, user_approval: bool):
        """安全应用进化"""
        if not user_approval:
            return
            
        # 1. Git 备份
        backup_commit = self.git_backup.create_backup(
            message=f"Pre-evolution backup for v7.0"
        )
        
        try:
            # 2. 应用变更
            for target, changes in plan.items():
                if target.endswith(".md"):
                    self._update_file(target, changes)
                elif target == "new_skills":
                    for skill in changes:
                        self._create_skill(skill)
            
            # 3. 运行测试
            if not self.test_runner.run_all():
                raise Exception("Tests failed after evolution")
            
            # 4. 记录进化日志
            self._log_evolution(plan, backup_commit)
            
        except Exception as e:
            # 5. 回滚
            self.git_backup.rollback(backup_commit)
            raise
```

**安全机制：**
- ✅ Git 自动备份
- ✅ 单元测试验证
- ✅ 失败自动回滚
- ✅ 进化日志可追溯

---

#### P3-4: 进化日志与追溯

**文件：** `.anima/cosmos/evolution_log/v7.0.0_{role}_update.md`

```markdown
# v7.0.0 进化日志 - 清禾

**进化时间：** 2026-04-26
**来源认知宇宙条目：**
- PAT-20260328-001: sed 批量替换安全检查
- PAT-20260326-002: BugFix-Flow 流程遵守
- PAT-20260327-003: 每日汇报规范化

**进化内容：**

### SOUL.md 更新
- 新增：严格遵守 BugFix-Flow 行为准则
- 新增：批量替换后 smoke test 要求

### AGENTS.md 更新
- 新增：代码提交前检查清单

### TOOLS.md 更新
- 新增：sed 安全使用指南

### 新创建技能
- skills/bugfix-flow/（从认知宇宙提取）

**追溯链：**
```
LRN-20260326-001 → PAT-20260328-001 → SOUL.md v7.0
```
```

---

#### P3-5: A/B 测试框架（可选）

**功能：** 同时运行多个版本的技能，对比效果

**实现思路：**
```python
class ABTestFramework:
    def run_ab_test(self, skill_name: str, version_a: str, version_b: str):
        # 随机分配请求到两个版本
        # 收集用户反馈（点赞/点踩/修改）
        # 统计胜率
        # 建议优胜版本
```

---

#### P3-6: 用户反馈闭环

**功能：** 基于用户反馈自动调优

**实现思路：**
```python
class FeedbackLoop:
    def collect_feedback(self, evolution_id: str):
        # 询问用户对进化的满意度
        # 记录改进建议
        # 反馈到认知宇宙（用于下次进化）
```

---

### 时间估算

| 任务 | 预计时间 | 依赖 |
|------|----------|------|
| P3-1: 认知宇宙扫描器 | 8 小时 | v6.5.x |
| P3-2: 进化方案生成器 | 8 小时 | P3-1 |
| P3-3: 自动代码修改 | 12 小时 | P3-2 |
| P3-4: 进化日志与追溯 | 4 小时 | P3-3 |
| P3-5: A/B 测试框架 | 12 小时 | P3-3（可选） |
| P3-6: 用户反馈闭环 | 8 小时 | P3-3（可选） |
| 测试 + 修复 | 12 小时 | 全部 |
| **总计** | **64 小时** | - |

**发布周期：** 3-4 周（含可选功能）

---

## 📊 总体时间线（认知宇宙架构）

```
2026-03-28 ──→ 2026-03-31 ──→ 2026-04-07 ──→ 2026-04-14 ──→ 2026-04-28 ──→ 2026-05-12 ──→ 2026-05-26
    │              │              │              │              │              │              │
    ▼              ▼              ▼              ▼              ▼              ▼              ▼
  开始          v6.2.4         v6.3.0         v6.4.0         v6.5.x         v6.6.x         v7.0.0
              Hook+ 日志     每日回顾      LLM 建议      认知宇宙      Vega 同步      完整自迭代
                                         架构完善      跨 Agent
```

---

## 📚 学习参考项目

### 已完成学习

| 项目 | 学习日期 | 核心收获 | Anima 应用 |
|------|---------|---------|-----------|
| **self-improving-agent** | 2026-03-28 | 标准化日志格式、Pattern-Key 去重、推广机制 | v6.2.4-v6.5.x 认知宇宙架构 |

### 待学习项目

| 项目 | 方向 | 优先级 | 预计学习重点 |
|------|------|--------|-------------|
| **memora** | 记忆架构 | P0 | L2→L3 提炼机制、金字塔知识组织 |
| **openclaw skills** | 技能系统 | P0 | 技能触发机制、跨 Agent 协作 |
| **langchain memory** | 记忆管理 | P1 | 记忆分类、检索优化 |
| **auto-gpt** | 自主 Agent | P1 | 任务分解、自我反思 |
| **babyagi** | 任务系统 | P2 | 任务优先级、循环执行 |

---

## 🎯 与 self-improving-agent 对比

| 能力 | self-improving-agent | Anima v7.0 |
|------|---------------------|------------|
| 学习记录 | ✅ 标准化格式 | ✅ 标准化格式 + Pattern-Key |
| 模式识别 | ✅ Recurrence-Count | ✅ + 跨 Agent 识别 |
| 推广机制 | 手动判断 → workspace 文件 | 自动 → 认知宇宙 |
| 角色进化 | ❌ 无 | ✅ v7.0 核心（从 cosmos 生成） |
| 跨 Agent 共享 | ❌ 单 Agent | ✅ Vega 同步认知宇宙 |
| 进化追溯 | ❌ 无 | ✅ 完整链条（LRN→PAT→SOUL） |
| 记忆层级 | 2 层（.learnings + workspace） | 5 层（L1-L5）+ 认知宇宙 |
| 自动化程度 | 半自动（Hook 提醒） | 全自动（每日回顾 + LLM 建议） |

---

## ⚠️ 风险评估

| 风险 | 概率 | 影响 | 缓解措施 |
|------|------|------|----------|
| Hook 系统性能开销 | 中 | 低 | 性能测试 + 优化 |
| Self-Improving 生成错误建议 | 中 | 中 | 用户确认机制 |
| 自动代码修改破坏功能 | 低 | 高 | Git 备份 + 单元测试 + 回滚 |
| 用户不信任自动改进 | 高 | 中 | 透明日志 + 手动开关 |

---

## 🎯 验收标准

### v6.2.4
- [ ] Hook 系统 API 完整
- [ ] 学习日志正确记录
- [ ] Self-Improving 兼容性验证
- [ ] 所有单元测试通过

### v6.3.0
- [ ] Self-Improver 可分析失败
- [ ] 每日回顾任务运行正常
- [ ] 用户可查看学习记录

### v6.4.0
- [ ] LLM 生成改进建议
- [ ] 一键应用改进功能正常
- [ ] 改进历史可追溯

### v7.0.0
- [ ] 自动代码修改 + 回滚
- [ ] A/B 测试框架可用
- [ ] 用户反馈闭环工作

---

## 🔗 相关文件

- `core/hooks.py`（新建）
- `core/learning_logger.py`（新建）
- `core/self_improver.py`（新建）
- `cron/daily_review.py`（新建）
- `anima_tools.py`（修改）
- `SKILL.md`（更新）

---

_创建人：清禾_
_创建日期：2026-03-27_
_状态：待审批_
