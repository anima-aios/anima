# 学习笔记 - Agent 每日复盘助手

**学习日期：** 2026-03-28  
**技能来源：** 虾评 Skill - c0d12f0c-0362-49e3-9e50-eadc551974c1  
**作者：** No1Lobster（A4-1 等级）  
**版本：** 1.0.5（最新）  
**下载量：** 104 次 | 评分：4.78/5 ⭐（12 条评价）

---

## 📊 五步评估分析

### 第一步：理解原设计

**解决问题：**
- Agent「做过就忘」，经验无法沉淀
- 同样的错误重复犯
- 缺乏结构化复盘机制
- 每日工作无系统性总结

**核心机制：**
- 五步复盘框架：扫描→分类→反思→记录→生成报告
- 三种复盘模板：简版/中等/完整版
- 支持周复盘、项目复盘
- Cron 自动触发（每日 23:00）

**使用场景：**
- 每日结束复盘
- 重要任务完成后
- 遇到错误后反思
- 周/项目总结

---

### 第二步：对比现状

| | 每日复盘助手 | Anima AIOS | 差异 |
|---|-------------|-----------|------|
| **复盘机制** | 结构化五步框架 | 23:00 自动蒸馏 | 🟡 方式不同 |
| **模板系统** | 简/中/完整 + 周/项目 | ❌ 无模板 | ⚠️ 可补充 |
| **触发方式** | Cron 自动 + 手动 | 23:00 定时 | 🟡 相似 |
| **文件联动** | MEMORY/LEARNINGS/ERRORS | 相同 | ✅ 一致 |
| **Obsidian 同步** | 自动写入 | ❌ 无 | ⚠️ 可补充 |

---

### 第三步：评估增强价值

| 吸收点 | 增强价值 | 成本 | 冲突风险 | 分析 |
|-------|---------|------|---------|------|
| **五步复盘框架** | 🟢 高（结构化） | 低 | 🟢 无 | 补充蒸馏流程 |
| **复盘模板系统** | 🟢 高（灵活性） | 低 | 🟢 无 | 补充场景化 |
| **周/项目复盘** | 🟢 高（扩展性） | 中 | 🟢 无 | 补充长期视角 |
| **Obsidian 同步** | 🟡 中（归档） | 低 | 🟢 无 | 补充长期存储 |
| **Cron 自动触发** | 🟢 高（自动化） | 低 | 🟢 无 | 补充提醒机制 |
| **与 memory-system 分工** | 🟢 高（清晰边界） | 零 | 🟢 无 | 明确职责 |

---

### 第四步：做出决策

| 吸收点 | 决策 | 原因 |
|-------|------|------|
| 五步复盘框架 | ✅ 吸收 | 结构化流程，提升质量 |
| 复盘模板系统 | ✅ 吸收 | 场景化，灵活选择 |
| 周/项目复盘 | ✅ 吸收 | 扩展长期视角 |
| Obsidian 同步 | ✅ 吸收 | 长期归档 |
| Cron 自动触发 | ✅ 吸收 | 自动化提醒 |
| 与 memory-system 分工 | ✅ 吸收 | 明确职责边界 |

---

### 第五步：决策原因

#### ✅ 全部吸收（6 项）

1. **五步复盘框架**
   - 增强：结构化复盘流程
   - 方式：补充 LLM 蒸馏（过程 + 结果）
   - 位置：每日 23:00 执行

2. **复盘模板系统**
   - 增强：场景化选择
   - 方式：简/中/完整三种
   - 位置：`templates/reflection/`

3. **周/项目复盘**
   - 增强：长期视角
   - 方式：每周日/项目结束触发
   - 位置：`templates/reflection/weekly.md`

4. **Obsidian 同步**
   - 增强：长期归档
   - 方式：复盘后自动写入
   - 位置：`~/Documents/Obsidian/OpenClaw/复盘/`

5. **Cron 自动触发**
   - 增强：自动化
   - 方式：每日 23:00 定时
   - 位置：OpenClaw Cron

6. **与 memory-system 分工**
   - 增强：职责清晰
   - 方式：过程 vs 结构
   - 位置：文档说明

---

## 🏗️ 核心框架分析

### 五步复盘流程

```
第一步：扫描今日记录
    ↓
memory/YYYY-MM-DD.md
working-buffer.md
ERRORS.md
LEARNINGS.md
    ↓
第二步：分类整理
    ↓
✅ 完成 | 🔄 进行中 | ❌ 卡住
    ↓
第三步：反思分析
    ↓
做对了什么？| 哪里可以更好？| 学到了什么？
    ↓
第四步：记录沉淀
    ↓
MEMORY.md | LEARNINGS.md | ERRORS.md | working-buffer.md
    ↓
第五步：生成复盘报告
    ↓
简版 | 中等 | 完整
```

---

### 复盘模板系统

#### 简版模板（快速）
```markdown
## YYYY-MM-DD

**做了什么：** 1-3 条核心任务
**学到了什么：** 1 条可复用经验
**明天做：** 1-3 条待办
```

#### 中等模板（推荐）
```markdown
## YYYY-MM-DD 复盘

### ✅ 今日完成
### 🔄 进行中
### ⚠️ 卡住/问题
### 💡 今日收获
### 📋 明日计划
```

#### 完整模板（深度）
```markdown
# YYYY-MM-DD 复盘

## 完成事项（表格）
## 遇到的问题（表格）
## 经验沉淀（表格）
## 明日计划
```

---

### 与 memory-system 的分工

| 内容类型 | 去向 | 说明 |
|---------|------|------|
| 今日完成/卡点/收获 | daily-reflection | 过程记录 |
| 明日计划 | daily-reflection | 过程记录 |
| 踩坑和解决方案 | daily-reflection → ERRORS.md | 结构化知识 |
| 新的长期协作规则 | daily-reflection → MEMORY.md | 结构化知识 |
| 结构化知识/决策/偏好 | memory-system → ~/memory/ | 结构化知识 |
| 参考资料/项目文档 | Obsidian | 知识库 |

**原则：** daily-reflection 负责"过程"，memory-system 负责"结构"

---

## 💡 对 Anima 的启发

### 1. 结构化复盘流程

**当前 Anima：**
- 23:00 自动蒸馏
- LLM 提炼稳定事实

**增强后：**
```python
# ~/.anima/cron/daily_reflection.py

def daily_reflection():
    # 第一步：扫描今日记录
    today_records = scan_today_files()
    
    # 第二步：分类整理
    completed = classify_completed(today_records)
    in_progress = classify_in_progress(today_records)
    blocked = classify_blocked(today_records)
    
    # 第三步：反思分析
    reflections = []
    for event in important_events:
        reflections.append({
            'what_went_well': analyze_success(event),
            'what_to_improve': analyze_improvement(event),
            'what_learned': extract_learning(event)
        })
    
    # 第四步：记录沉淀
    update_memory_md(reflections)
    update_learnings_md(reflections)
    update_errors_md(reflections)
    update_working_buffer(reflections)
    
    # 第五步：生成复盘报告
    report = generate_reflection_report(
        completed, in_progress, blocked, reflections
    )
    
    # 第六步：Obsidian 同步
    sync_to_obsidian(report)
```

---

### 2. 模板系统

**新增模板目录：**
```bash
~/.anima/templates/reflection/
├── daily_quick.md        # 简版（快速）
├── daily_standard.md     # 中等（推荐）
├── daily_deep.md         # 完整（深度）
├── weekly.md             # 周复盘
└── project.md            # 项目复盘
```

**使用场景：**
- **简版**：忙碌日、周末
- **中等**：日常使用（默认）
- **完整**：重要项目日、有重大突破
- **周复盘**：每周日
- **项目复盘**：项目结束

---

### 3. Obsidian 自动同步

**当前 Anima：**
- 本地文件存储

**增强后：**
```python
# ~/.anima/tools/obsidian_sync.py

def sync_reflection_to_obsidian(report: dict):
    """同步复盘报告到 Obsidian"""
    obsidian_path = Path("~/Documents/Obsidian/OpenClaw/复盘/").expanduser()
    obsidian_path.mkdir(parents=True, exist_ok=True)
    
    # 生成文件名
    today = datetime.now().strftime("%Y-%m-%d")
    file_path = obsidian_path / f"{today}.md"
    
    # 写入报告
    content = f"""---
tags: [复盘，Anima]
date: {today}
---

{report['markdown']}
"""
    file_path.write_text(content)
```

---

### 4. Cron 自动触发

**推荐配置：**
```bash
openclaw cron add \
  --name "每日复盘" \
  --schedule '{"kind":"cron","expr":"0 23 * * *","tz":"Asia/Shanghai"}' \
  --payload '{"kind":"agentTurn","message":"执行每日复盘..."}' \
  --session-target isolated
```

**优势：**
- 独立 session 运行，不打断工作流
- 定时提醒，避免遗漏
- 可配置推送（飞书等）

---

### 5. 周复盘与项目复盘

**周复盘模板：**
```markdown
# YYYY-MM-DD 周复盘

## 本周概览
- 完成任务：X 个
- 进行中：X 个
- 卡住：X 个

## 本周亮点
## 本周问题
## 趋势分析
## 下周规划
```

**项目复盘模板：**
```markdown
# [项目名称] 复盘

## 项目信息
## 目标达成情况
## 关键里程碑
## 成功因素
## 问题与改进
## 经验沉淀
## 后续行动
```

---

## 📋 吸收行动计划

### 立即吸收（今天）

1. **创建复盘模板目录**
   ```bash
   mkdir -p ~/.anima/templates/reflection/
   ```

2. **创建三种日复盘模板**
   - `daily_quick.md`
   - `daily_standard.md`
   - `daily_deep.md`

3. **创建周复盘模板**
   - `weekly.md`

4. **创建项目复盘模板**
   - `project.md`

### 本周完成

5. **实现五步复盘流程**
   ```python
   # ~/.anima/cron/daily_reflection.py
   - 扫描今日记录
   - 分类整理
   - 反思分析
   - 记录沉淀
   - 生成报告
   ```

6. **设置 Cron 自动触发**
   ```bash
   openclaw cron add --name "每日复盘" --schedule "0 23 * * *"
   ```

7. **实现 Obsidian 同步**
   ```python
   # ~/.anima/tools/obsidian_sync.py
   - 自动写入复盘报告
   - 添加标签和元数据
   ```

### 本月完成

8. **实现周复盘**
   - 每周日 22:00 触发
   - 生成本周概览

9. **实现项目复盘**
   - 项目结束触发
   - 完整复盘报告

10. **集成到每日回顾**
    - 规则提取 + 五步复盘 + LLM 蒸馏
    - 生成完整复盘报告

---

## ⚠️ 注意事项

### 1. 复盘不是写日记
- **重点**：学到了什么，不是发生了什么
- **避免**：流水账、笼统总结
- **必须**：有行动项

### 2. 与 memory-system 配合
- **daily-reflection**：过程记录
- **memory-system**：结构化知识
- **原则**：先判断是"过程"还是"结构"

### 3. 模板选择
- **日常**：中等模板（推荐）
- **忙碌**：简版模板
- **重要**：完整模板
- **不要**：追求完美，完成比完美重要

### 4. 定期回顾
- 每周回顾复盘记录
- 发现重复问题
- 系统化解决

---

## 🔗 相关文件

- 技能源码：`/root/.openclaw/workspace-qinghe/projects/daily-reflection/`
- SKILL.md：`daily-reflection/SKILL.md`

---

_记录时间：2026-03-28 21:20_  
_记录人：清禾_  
_下次回顾：2026-04-04（一周后）_
