# Anima AIOS - 技能吸收合并分析报告 v3.4

**创建日期：** 2026-03-31  
**更新人：** 清禾  
**目的：** 研究 clawhub 高评分技能，评估吸收合并进 Anima 未来版本的可行性

---

## 📊 技能研究总览

| 技能名 | 评分 | 核心能力 | 评估结果 |
|--------|------|---------|---------|
| adaptive-reasoning | ⭐ 3.754 | 6维度复杂度评估、自动推理激活 | ✅ 已在 v6.3.x 规划 |
| keep-learning | ⭐ 3.258 | 本地知识学习、三层知识架构 | ⚠️ 部分吸收 |
| learning-method-coach | ⭐ 3.222 | 学习计划生成、检索练习 | ⚠️ 概念吸收 |
| clawmage-learning-loop | ⭐ 3.176 | 主动学习引擎、决策追踪、教训生命周期 | ✅ 高优先级吸收 |
| memory-tiering | ⭐ 1.217 | HOT/WARM/COLD 三层记忆 | ⚠️ 概念吸收 |

---

## 🔍 重点技能深度分析

### 1. clawmage-learning-loop（评分 3.176）⭐⭐⭐⭐⭐

**定位：** 主动学习引擎，让 Agent 每天主动反思、学习、进化

**核心机制：**

```
┌─────────────────────────────────────────────────────────────┐
│                      Learning Loop 核心                      │
├─────────────────────────────────────────────────────────────┤
│  Capture (实时)  │  Reflect (夜间)  │  Review (交错链)      │
│  ─────────────  │  ─────────────  │  ────────────────      │
│  · 日记          │  · 读取今日日记  │  🌙 Nightly (每日)    │
│  · 决策          │  · 提取教训     │  📊 Monthly (每月)    │
│  · 纠正          │  · 处理收件箱   │  📅 Quarterly (每季)  │
│  · 快速捕获      │  · 更新记忆     │  🎆 Year-End (年度)  │
└─────────────────────────────────────────────────────────────┘
```

**独特创新点：**

| 创新点 | 说明 | Anima 现状 | 吸收建议 |
|--------|------|-----------|---------|
| **决策追踪系统** | 按类别（tool-selection/strategy/communication等）追踪决策质量 | 无此系统 | v6.5.x 吸收 |
| **教训生命周期** | ACTIVE → VALIDATED → CHALLENGED → ARCHIVED | Self-ReflectionEngine 有但较简单 | v6.5.x 增强 |
| **交错复习链** | 夜间→月度→季度→年度，分层复习 | 每日复盘已有，周/月/年缺失 | v6.9.x 补充 |
| **纠正 Promotion** | 3次重复后询问用户提升为永久规则 | LearningSignalsDetector 有但无此机制 | v6.3.x 增强 |
| **安静日协议** | 空闲时间做记忆维护 | 无此概念 | v6.4.x 补充 |
| **分类追踪** | "我在 tool-selection 上 90% 准确，但 strategy 上 60%" | 无此能力 | v6.5.x 新增 |

**决策类别体系：**
```markdown
- tool-selection    # 工具选择
- strategy          # 策略规划
- communication     # 沟通方式
- architecture      # 架构设计
- spending          # 资源使用
- creative          # 创意决策
- process           # 流程选择
```

**教训格式：**
```markdown
# LESSON-NNN: [标题]

**Date:** YYYY-MM-DD
**Status:** ACTIVE | VALIDATED | CHALLENGED | ARCHIVED
**Source:** correction | reflection | decision outcome

## The Lesson
[一个可执行的陈述]

## Generalization
[这类问题在哪里出现？]

## Evidence
- [第一个实例 — 日期、上下文]
```

**吸收优先级：★★★★★（最高）**

---

### 2. keep-learning（评分 3.258）⭐⭐⭐⭐

**定位：** 从本地目录学习知识并存储到 Agent 记忆

**三层知识架构：**

| 层级 | 存储位置 | 内容 | 目的 |
|------|---------|------|------|
| **L1 Core Memory** | Agent Memory | 关键结论、核心概念、决策 | 对话自动浮现 |
| **L2 Knowledge Index** | Agent Memory | 文件路径、摘要、关键词映射 | 知道知识在哪 |
| **L3 Source Files** | Local filesystem | 完整原始内容 | 需要时通过 read_file 深度挖掘 |

**增量学习检测：**
```bash
# 1. 已提交变更
git diff <last-commit> HEAD --name-only

# 2. 未提交变更
git status --porcelain

# 合并两者，确保本地编辑也被学习
```

**与 Anima 5层记忆架构对比：**

| Anima L1-L5 | keep-learning L1-L3 | 关系 |
|-------------|---------------------|------|
| L1 工作记忆 | - | 更侧重短期上下文 |
| L2 情景记忆 | L1 Core Memory | 部分重叠 |
| L3 语义记忆 | L2 Knowledge Index | 部分重叠 |
| L4 知识宫殿 | - | Anima 独有 |
| L5 元认知 | - | Anima 独有 |
| L3 源文件 | L3 Source Files | 完全一致 |

**吸收建议：** 
- 增量学习检测机制可吸收进 v6.6.x 记忆成长
- 三层架构概念已在 Anima L1-L3 中有体现

**吸收优先级：★★★☆☆**

---

### 3. learning-method-coach（评分 3.222）⭐⭐⭐

**定位：** 基于学习科学生成可执行的学习计划

**核心方法：**

| 方法 | 说明 | 对应学习科学原理 |
|------|------|-----------------|
| **检索练习** | 不看资料写出核心概念 | Testing Effect |
| **间隔复习** | 按遗忘曲线安排复习 | Spaced Repetition |
| **交错练习** | 不同类型问题混合练习 | Interleaving |
| **自测** | 主动检测自己掌握程度 | Metacognition |
| **输出驱动** | 能解释、能应用、能教人 | Feynman Technique |

**输出模板：**
```markdown
- 学习目标：<目标>
- 阶段拆分：<模块 1/2/3>
- 每周安排：<学习 + 自测 + 复盘>
- 检索练习：<如何主动回忆>
- 间隔安排：<何时复习>
- 完成标准：<能否解释/应用/教别人>
```

**与 Anima 关系：**
- 此技能更多是给用户的学习教练
- 其核心方法（检索练习、间隔复习）可融入 Anima 的学习系统
- Anima 的 Self-ReflectionEngine 已部分实现

**吸收建议：**
- 概念吸收：检索练习、间隔复习融入 v6.7.x 推理成长
- "能解释、能应用、能教人"作为学习完成标准

**吸收优先级：★★★☆☆**

---

### 4. memory-tiering（评分 1.217）⭐⭐

**定位：** HOT/WARM/COLD 三层记忆分层

**三层设计：**

| 层级 | 焦点 | 管理策略 |
|------|------|---------|
| **🔥 HOT** | 当前会话、活跃任务、临时凭证、近期目标 | 频繁更新，任务完成后激进清理 |
| **🌡️ WARM** | 用户偏好、稳定配置、recurring interests | 偏好变化时更新 |
| **❄️ COLD** | 长期归档、历史决策、项目里程碑、提炼教训 | 归档阶段更新，详细度被摘要替代 |

**重组流程：**
```
触发条件：手动 或 /compact 后自动

Step 1: Ingest & Audit
  - 读取三层 + 最近日记
  - 识别"死上下文"（已完成任务、已解决bug）

Step 2: Tier Redistribution
  - → HOT: 未来 2-3 轮需要的内容
  - → WARM: 关于用户/系统的永久性新事实
  - → COLD: 已完成的高层项目摘要

Step 3: Pruning & Summarization
  - 从 COLD 移除细粒度细节
  - HOT 中凭证指向根文件而非存储原始密钥

Step 4: Verification
  - 确保没有关键信息丢失
  - 确保 HOT 足够小以高效使用
```

**与 Anima 记忆衰减对比：**

| memory-tiering | Anima memory-guardian |
|----------------|---------------------|
| 人工触发/compact后 | 自动贝叶斯衰减 |
| HOT/WARM/COLD 定性 | importance 0.1-1.0 定量 |
| 重组时统一处理 | 持续衰减监控 |

**吸收建议：**
- HOT/WARM/COLD 分层概念可融入 v6.6.x 记忆成长
- 定量评分 vs 定性分层可以结合

**吸收优先级：★★☆☆☆**

---

## 📈 吸收合并建议总表

### v6.3.x - 学习成长（已规划）

**新增吸收点：**

| 序号 | 吸收点 | 来源 | 实现内容 | 优先级 |
|------|--------|------|---------|--------|
| 1 | **纠正 Promotion 规则** | clawmage-learning-loop | 3次重复后询问用户提升为永久规则 | P0 |
| 2 | **学习信号分类** | clawmage-learning-loop | 高优先级（correction）vs 低优先级（one-time） | P0 |

### v6.4.x - 效率成长（已规划）

**新增吸收点：**

| 序号 | 吸收点 | 来源 | 实现内容 | 优先级 |
|------|--------|------|---------|--------|
| 1 | **安静日协议** | clawmage-learning-loop | 空闲时间做记忆维护 | P1 |
| 2 | **增量学习检测** | keep-learning | git diff + git status 检测变更文件 | P1 |

### v6.5.x - 知识成长（增强）

**新增/增强吸收点：**

| 序号 | 吸收点 | 来源 | 实现内容 | 优先级 |
|------|--------|------|---------|--------|
| 1 | **决策追踪系统** | clawmage-learning-loop | 按类别追踪决策质量，准确率统计 | P0 |
| 2 | **教训生命周期增强** | clawmage-learning-loop | ACTIVE→VALIDATED→CHALLENGED→ARCHIVED 完整流程 | P0 |
| 3 | **分类准确率报告** | clawmage-learning-loop | "tool-selection 90% / strategy 60%" | P1 |

### v6.6.x - 记忆成长（增强）

**新增/增强吸收点：**

| 序号 | 吸收点 | 来源 | 实现内容 | 优先级 |
|------|--------|------|---------|--------|
| 1 | **HOT/WARM/COLD 概念融入** | memory-tiering | 定性分层 + 定量评分结合 | P1 |
| 2 | **记忆重组触发机制** | memory-tiering | /compact 后自动重组 | P1 |

### v6.7.x - 推理成长（增强）

**新增吸收点：**

| 序号 | 吸收点 | 来源 | 实现内容 | 优先级 |
|------|--------|------|---------|--------|
| 1 | **检索练习机制** | learning-method-coach | 主动回忆代替重复阅读 | P1 |
| 2 | **学习完成标准** | learning-method-coach | 能解释、能应用、能教人 | P1 |

### v6.9.x - 复盘成长（增强）

**新增吸收点：**

| 序号 | 吸收点 | 来源 | 实现内容 | 优先级 |
|------|--------|------|---------|--------|
| 1 | **交错复习链** | clawmage-learning-loop | 夜间→月度→季度→年度 | P1 |
| 2 | **月度决策准确率报告** | clawmage-learning-loop | 按类别统计准确率 | P1 |
| 3 | **年度复盘** | clawmage-learning-loop | 全年模式识别、教训验证 | P1 |

---

## 🎯 核心建议

### 最高优先级吸收（立即规划）

1. **clawmage-learning-loop 的决策追踪系统**
   - 这是 Anima 目前完全没有的能力
   - 可以让 Anima 有"知道自己擅长什么、不擅长什么"的能力
   - 影响 v6.5.x 知识成长

2. **clawmage-learning-loop 的教训生命周期**
   - 比现有的 Self-ReflectionEngine 更完善
   - 有明确的状态流转（ACTIVE→VALIDATED→CHALLENGED→ARCHIVED）
   - 影响 v6.5.x 知识成长

3. **clawmage-learning-loop 的纠正 Promotion 规则**
   - 3次重复后自动询问用户，提升为永久规则
   - 比现有的 LearningSignalsDetector 更主动
   - 影响 v6.3.x 学习成长

### 中期规划

4. **keep-learning 的增量学习检测**
   - git diff + git status 机制
   - 确保增量更新
   - 影响 v6.6.x 记忆成长

5. **memory-tiering 的 HOT/WARM/COLD 概念**
   - 与现有的 importance 评分结合
   - 更直观的管理界面
   - 影响 v6.6.x 记忆成长

### 概念吸收

6. **learning-method-coach 的学习方法论**
   - 检索练习、间隔复习、交错练习
   - 融入 Anima 的学习系统设计
   - 影响 v6.7.x 推理成长

---

## 📊 版本规划更新建议

### v6.5.x 增强 - 知识成长 v1.1

**新增核心文件：**
```
~/.anima/
├── decisions/
│   ├── DEC-NNN-short-name.md   # 决策追踪
│   └── categories.json         # 类别定义
├── lessons/
│   ├── ACTIVE/                 # 活跃教训
│   ├── VALIDATED/              # 已验证教训
│   ├── CHALLENGED/             # 被质疑教训
│   └── ARCHIVED/               # 归档教训
└── reviews/
    ├── monthly/                # 月度复盘
    └── quarterly/              # 季度复盘
```

### v6.9.x 增强 - 复盘成长 v1.1

**新增交错复习链：**
```
🌙 Nightly  →  📊 Monthly  →  📅 Quarterly  →  🎆 Year-End
 每日          每月1日       每季度首月        每年1月1日
```

---

## 🔄 下一步行动

1. **本周**：将 clawmage-learning-loop 的决策追踪系统纳入 v6.5.x 规划
2. **下周**：创建决策追踪系统的技术设计文档
3. **本月**：开始 v6.5.x 开发（知识成长 + 决策追踪）

---

_最后更新：2026-03-31_  
_清禾_
