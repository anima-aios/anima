# Anima AIOS - v6.4.0 开发计划

**版本主题**：效率优化 + 自动化驱动
**创建日期**：2026-04-02
**创建人**：清禾
**计划启动**：2026-04-02（用户要求提前启动）
**计划完成**：2026-04-16（2 周）

---

## 🎯 版本目标

1. **Token 消耗减少 60-80%** — 通过 5 步压缩流程
2. **冷启动速度提升 50%+** — 冷启动快照
3. **画像数据每日自动更新** — 解决 v6.3.0 观察期发现的自动化缺口
4. **反复问题可量化追踪** — Recurring Pattern Detection
5. **Promotion 流程规范化** — Promotion Decision Tree

---

## 📋 功能清单（10 个）

### P0 功能（5 个）- 必须完成

| # | 功能 | 复杂度 | 依赖 | 预计工时 |
|---|------|--------|------|---------|
| 1 | **5 步压缩流程** | 高 | 无 | 8h |
| 2 | **冷启动快照** | 中 | 功能 1 | 4h |
| 3 | **Recurring Pattern Detection** | 中 | 无 | 4h |
| 4 | **Promotion Decision Tree** | 低 | 功能 3 | 2h |
| 5 | **每日任务自动生成** | 中 | 无 | 4h |

### P1 功能（5 个）- 尽量完成

| # | 功能 | 复杂度 | 依赖 | 预计工时 |
|---|------|--------|------|---------|
| 6 | **去重检测**（TF-IDF） | 高 | 功能 1 | 6h |
| 7 | **时效性过滤** | 中 | 功能 1 | 4h |
| 8 | **Token 估算报告** | 低 | 无 | 2h |
| 9 | **LLM 批量协同** | 高 | 无 | 6h |
| 10 | **健康监控仪表盘** | 中 | 无 | 4h |

**总预计工时**：44 小时

---

## 🗓️ 开发计划

### 第 1 周（04.02 - 04.09）

**目标**：完成所有 P0 功能

| 日期 | 任务 | 交付物 |
|------|------|---------|
| 04.02 | 创建开发分支 + 制定详细计划 | develop-v6.4 分支 + PLAN_v6.4.0.md |
| 04.03 | **功能 1：5 步压缩流程** | `core/memory_compressor.py` |
| 04.04 | **功能 2：冷启动快照** | `core/cold_start_snapshot.py` |
| 04.05 | **功能 3：Recurring Pattern Detection** | `learnings/patterns/` |
| 04.06 | **功能 4：Promotion Decision Tree** | `core/promotion_engine.py` |
| 04.07 | **功能 5：每日任务自动生成** | `core/daily_quest_generator.py` |
| 04.08 | P0 功能联调 + 单元测试 | 34 个单元测试 |
| 04.09 | P0 功能 CR 审查 | CR 报告 |

### 第 2 周（04.09 - 04.16）

**目标**：完成 P1 功能 + 发布准备

| 日期 | 任务 | 交付物 |
|------|------|---------|
| 04.09 | P1 功能开发 | 功能 6-7 |
| 04.10 | P1 功能开发 | 功能 8-10 |
| 04.11 | P1 功能联调 | 集成测试 |
| 04.12 | 文档更新 | SKILL.md、RELEASE_v6.4.0.md |
| 04.13 | 全量测试 + BugFix | 测试报告 |
| 04.14 | CR 审查 + 发布 | v6.4.0 tag |
| 04.15-16 | 缓冲日 | - |

---

## 📁 核心文件

```
~/.anima/
├── core/
│   ├── memory_compressor.py      # 5 步压缩流程
│   ├── cold_start_snapshot.py    # 冷启动快照
│   ├── daily_quest_generator.py  # 每日任务自动生成
│   ├── promotion_engine.py       # Promotion Decision Tree
│   └── llm_queue.py             # LLM 批量协同
├── metrics/
│   ├── token_tracker.py          # Token 用量追踪
│   └── health_dashboard.py       # 健康监控仪表盘
├── learnings/
│   └── patterns/                # Recurring Pattern 存储
│       └── README.md
└── tools/
    ├── compress.py               # 压缩工具
    └── snapshot.py               # 快照生成工具
```

---

## 🔧 核心技术点

### 1. 5 步压缩流程

```
输入文本
  ↓
1. 分块（Chunk）— 按语义/长度分块
  ↓
2. 去重（Dedupe）— TF-IDF + 0.85 阈值
  ↓
3. 过滤（Filter）— 时效性标记 + 低价值过滤
  ↓
4. 提炼（Distill）— LLM 压缩保留核心
  ↓
5. 输出（Output）— 压缩后文本
```

### 2. Recurring Pattern Detection

```python
# Pattern-Key 格式：category.action.detail
# 例如：coding.sed_safety, workflow.cr_check

# 追踪机制
{
    "pattern_key": "coding.sed_safety",
    "recurrence_count": 3,
    "first_seen": "2026-03-26",
    "last_seen": "2026-04-02",
    "affected_files": ["bugfix_flow.py", "sed_wrapper.py"]
}
```

### 3. Promotion Decision Tree

```
学习条目类型判断
    ↓
是行为/风格相关？
    ├── Yes → Promote to SOUL.md
    └── No
        ↓
    是工作流/自动化相关？
        ├── Yes → Promote to AGENTS.md
        └── No
            ↓
        是工具相关？
            ├── Yes → Promote to TOOLS.md
            └── No → Keep in .learnings/
```

### 4. 每日任务自动生成

```python
# 每天 04:00 Cron 触发
def daily_quest_generator():
    # 1. 读取昨日完成情况
    # 2. 生成今日任务（根据薄弱维度加权）
    # 3. 写入 daily_quests/{date}.json
    # 4. 触发画像重新计算
```

---

## ✅ 验收标准

### P0（必须通过）
- [ ] 5 步压缩后体积减少 60-80%
- [ ] 冷启动速度提升 50%+
- [ ] Recurring Pattern 可正确追踪
- [ ] Promotion 流程符合 Decision Tree
- [ ] 每日任务自动生成正常

### P1（尽量通过）
- [ ] 去重率>70%
- [ ] 时效性过滤准确
- [ ] Token 报告可视化
- [ ] LLM 批量处理正常
- [ ] 健康仪表盘显示正常

### 通用
- [ ] 单元测试覆盖率 > 80%
- [ ] 向后兼容（不影响 v6.3.0 功能）
- [ ] 文档完整

---

## 🚀 发布检查清单

### 发布前
- [ ] 版本号统一（所有文件）
- [ ] 自测通过（功能测试 + 回归测试）
- [ ] CR 请求已发送
- [ ] CR 反馈已处理

### 发布后
- [ ] Git tag v6.4.0
- [ ] GitHub release 创建
- [ ] SKILL.md 更新
- [ ] CHANGELOG.md 更新

---

## 📊 风险评估

| 风险 | 概率 | 影响 | 缓解 |
|------|------|------|------|
| LLM 压缩质量不稳定 | 中 | 中 | 多模型对比，选择最优 |
| 冷启动快照与现有架构冲突 | 低 | 高 | 先做兼容性测试 |
| 5 步压缩性能瓶颈 | 中 | 低 | 异步处理 + 进度提示 |

---

## 🔗 相关文档

- `PLAN_VERSIONS_V2.md` — 版本路线图
- `PLAN_v7.0_SELF_IMPROVING.md` — Self-Improving 详细规划
- `anima-aios/core/` — 核心模块目录

---

_创建人：清禾_
_创建时间：2026-04-02_
_状态：开发中_
