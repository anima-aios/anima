# Anima AIOS × OpenClaw Dreaming 兼容性适配方案

**版本：** v1.0  
**作者：** 清禾  
**日期：** 2026-04-07  
**状态：** 技术方案（待评审）

---

## 1. 背景与目标

### 1.1 背景

OpenClaw 2026.4.5 引入了一套完整的**记忆睡眠整合系统 Dreaming**，包含三阶段协作架构（Light/Deep/REM）、6 维加权评分模型、以及 Dream Diary 输出机制。

Anima AIOS 已有 5 层记忆架构（L1-L5）和 `memory_watcher.py` 文件监听系统，具备与 OpenClaw Dreaming 对接的基础能力。

### 1.2 目标

| 目标层级 | 描述 | 优先级 |
|---------|------|--------|
| **P0** | Anima 能捕获 OpenClaw Dreaming 的 Deep 阶段输出（`memory/dreaming/deep/`） | 必须 |
| **P1** | Anima 能读取 Dream Diary（`DREAMS.md`）作为洞察来源 | 应该 |
| **P2** | 借鉴 Dreaming 评分模型优化 Anima promotion_engine | 可以 |

### 1.3 兼容性判断

经分析，Anima 的 `memory_watcher.py` **天然兼容** OpenClaw Dreaming 的文件输出结构：

```
OpenClaw 写入:
  memory/dreaming/deep/2026-04-07.md  ✅ 被 memory/*.md 模式匹配
  DREAMS.md                            ❌ 根目录，需增强
  
Anima 监听:
  ~/.openclaw/workspace-{id}/memory/*.md  ✅ 完整覆盖 dreaming/deep/
```

---

## 2. 技术方案概览

### 2.1 架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                    OpenClaw memory-core                          │
│  ┌─────────┐    ┌─────────┐    ┌─────────┐                     │
│  │  Light  │───▶│   REM   │───▶│  Deep   │───▶ MEMORY.md      │
│  └─────────┘    └─────────┘    └─────────┘                     │
│       │             │             │                              │
│       ▼             ▼             ▼                              │
│  memory/dreaming/light/    memory/dreaming/deep/   DREAMS.md   │
│       (不写入)         (被捕获)            (根目录)              │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Anima memory_watcher                            │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ 1. 捕获 memory/dreaming/deep/*.md                        │   │
│  │ 2. 解析 Deep Sleep 结构化内容                           │   │
│  │ 3. 写入 L2 情景记忆 (facts/episodic/)                  │   │
│  │ 4. 可选：解析 DREAMS.md 作为洞察                        │   │
│  └──────────────────────────────────────────────────────────┘   │
│                             │                                    │
│                             ▼                                    │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ 5. 触发 promotion_engine 重新评分                       │   │
│  │ 6. 更新认知画像 (EXP/cognition_profile)                 │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

### 2.2 方案对比

| 方案 | 改动范围 | 兼容性 | 工作量 | 推荐 |
|------|----------|--------|--------|------|
| **A. 零代码（仅配置）** | 仅 openclaw.json | ⭐⭐⭐⭐⭐ | 0h | ✅ 立即执行 |
| **B. 增强 memory_watcher** | 约 50 行 | ⭐⭐⭐⭐ | 2h | ✅ 本周完成 |
| **C. 融合评分模型** | 约 100 行 | ⭐⭐⭐ | 4h | ⚠️ v6.5 考虑 |

---

## 3. 方案 A：零代码配置（立即执行）

### 3.1 配置步骤

在 OpenClaw 的 `openclaw.json` 中添加：

```json
{
  "plugins": {
    "entries": {
      "memory-core": {
        "config": {
          "dreaming": {
            "enabled": true,
            "frequency": "0 3 * * *",
            "timezone": "Asia/Shanghai"
          }
        }
      }
    }
  }
}
```

### 3.2 预期效果

| 时间 | 事件 | Anima 行为 |
|------|------|-----------|
| 每天 03:00 | OpenClaw 执行 Deep 阶段 | - |
| 每天 03:00+ | 写入 `memory/dreaming/deep/YYYY-MM-DD.md` | memory_watcher 捕获 → L2 |
| 每天 04:00 | Anima 每日任务生成 | 使用新摄入的 Dreaming 内容 |

### 3.3 验证方法

```bash
# 1. 检查 OpenClaw dreaming 配置
openclaw doctor

# 2. 查看 dreaming 目录
ls -la ~/.openclaw/workspace/memory/dreaming/deep/

# 3. 检查 Anima L2 记忆
cat ~/.anima/{agent_name}/facts/YYYY-MM-DD.json | grep -i dreaming
```

---

## 4. 方案 B：增强 memory_watcher（本周完成）

### 4.1 新增功能

| 功能 | 描述 | 文件改动 |
|------|------|---------|
| **DREAMS.md 监听** | 读取根目录的 Dream Diary | `memory_watcher.py` |
| **Deep Sleep 解析器** | 解析 `## Deep Sleep` 结构化块 | 新增 `dreaming_parser.py` |
| **类型标记** | 标记来源为 `dreaming_light/rem/deep` | L2 存储逻辑 |

### 4.2 详细设计

#### 4.2.1 新增文件：`dreaming_parser.py`

```python
# ─── dreaming_parser.py ───────────────────────────────────────────

"""
解析 OpenClaw Dreaming 输出的结构化内容
支持: Deep Sleep 总结, REM 洞察, Dream Diary
"""

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import List, Optional
import re


@dataclass
class DreamingEntry:
    """Dreaming 解析结果"""
    phase: str           # "light" | "deep" | "rem" | "diary"
    date: str            # YYYY-MM-DD
    summary: str         # 总结文本
    promoted_items: List[str]  # Deep 阶段 promote 的条目
    themes: List[str]    # REM 阶段发现的主题
    raw_content: str     # 原始内容


class DreamingParser:
    """Dreaming 内容解析器"""
    
    # Deep Sleep 标记
    DEEP_SLEEP_PATTERN = re.compile(
        r'##\s*Deep\s*Sleep\s*\n(.*?)(?=\n##|\Z)', 
        re.DOTALL
    )
    
    # REM Sleep 标记
    REM_SLEEP_PATTERN = re.compile(
        r'##\s*REM\s*Sleep\s*\n(.*?)(?=\n##|\Z)', 
        re.DOTALL
    )
    
    # Promoted 条目
    PROMOTED_PATTERN = re.compile(
        r'^\s*[-*]\s+(.+)$', 
        re.MULTILINE
    )
    
    # Theme 标签
    THEME_PATTERN = re.compile(
        r'theme:?\s*[`"\']([^`"\']+)[`"\']',
        re.IGNORECASE
    )
    
    def parse_deep_file(self, filepath: Path) -> Optional[DreamingEntry]:
        """解析 memory/dreaming/deep/YYYY-MM-DD.md"""
        content = filepath.read_text(encoding='utf-8')
        date = filepath.stem  # YYYY-MM-DD
        
        # 提取 Deep Sleep 块
        deep_match = self.DEEP_SLEEP_PATTERN.search(content)
        summary = deep_match.group(1).strip() if deep_match else ""
        
        # 提取 promote 条目
        promoted = self.PROMOTED_PATTERN.findall(summary)
        
        # 提取主题
        themes = self.THEME_PATTERN.findall(summary)
        
        return DreamingEntry(
            phase="deep",
            date=date,
            summary=summary,
            promoted_items=promoted,
            themes=themes,
            raw_content=content
        )
    
    def parse_dreams_md(self, filepath: Path) -> List[DreamingEntry]:
        """解析 DREAMS.md（Dream Diary）"""
        content = filepath.read_text(encoding='utf-8')
        entries = []
        
        # 按日期分割
        date_blocks = re.split(r'^#\s+', content, flags=re.MULTILINE)
        for block in date_blocks:
            if not block.strip():
                continue
            # 简单解析：取第一行作为日期/标题，后续作为内容
            lines = block.split('\n')
            if len(lines) < 2:
                continue
            date_str = lines[0].strip()
            body = '\n'.join(lines[1:]).strip()
            
            entries.append(DreamingEntry(
                phase="diary",
                date=date_str,
                summary=body[:200],  # 截断
                promoted_items=[],
                themes=self.THEME_PATTERN.findall(body),
                raw_content=body
            ))
        
        return entries
```

#### 4.2.2 修改 `memory_watcher.py`

```python
# ─── memory_watcher.py 新增 ────────────────────────────────────────

from .dreaming_parser import DreamingParser, DreamingEntry

class MemoryWatcher:
    # ... 现有代码 ...
    
    def __init__(self, config: Optional[Dict] = None):
        # ... 现有初始化 ...
        
        # 新增：DREAMS.md 路径
        self.dreams_md = self.watch_dir.parent / "DREAMS.md"
        self.dreaming_parser = DreamingParser()
        
        # 新增：最后处理 dreaming 的时间戳（避免重复处理）
        self._last_dreaming_check: float = 0
    
    def _detect_watch_dir(self) -> Path:
        """增强：自动检测 memory/ 和根目录"""
        watch_path = os.getenv("ANIMA_WATCH_DIR", "")
        if watch_path:
            return Path(watch_path)
        
        watch_path = self.config.get("watch_dir", "")
        if watch_path and watch_path != "auto":
            return Path(watch_path)
        
        openclaw_dir = Path.home() / ".openclaw"
        for ws in openclaw_dir.glob("workspace-*/memory"):
            return ws
        
        return openclaw_dir / "workspace" / "memory"
    
    def handle_file_change(self, filepath: str):
        """处理文件变更 - 增强对 dreaming 目录的支持"""
        path = Path(filepath)
        
        # ── 原有逻辑：memory/*.md ──
        if "memory/dreaming/deep" in str(filepath):
            self._handle_dreaming_deep(path)
            return
        
        # ── 原有逻辑：其他 memory 文件 ──
        if "memory/" in str(filepath) and path.suffix == '.md':
            self._handle_memory_file(path)
            return
        
        # ── 新增：DREAMS.md ──
        if path.name == "DREAMS.md":
            self._handle_dreams_md(path)
            return
    
    def _handle_dreaming_deep(self, path: Path):
        """处理 memory/dreaming/deep/ 文件"""
        entry = self.dreaming_parser.parse_deep_file(path)
        if not entry:
            return
        
        # 写入 L2 记忆，带 dreaming 标记
        self._write_to_l2(
            content=entry.summary,
            source_type="dreaming_deep",
            date=entry.date,
            tags=["dreaming", "deep", "memory_consolidation"]
        )
        
        # 如果有 promote 条目，逐条写入
        for item in entry.promoted_items:
            self._write_to_l2(
                content=item,
                source_type="dreaming_promoted",
                date=entry.date,
                tags=["dreaming", "promoted"]
            )
        
        logger.info(f"[Dreaming] 捕获 Deep 阶段 {entry.date}，{len(entry.promoted_items)} 条目")
    
    def _handle_dreams_md(self, path: Path):
        """处理 DREAMS.md（Dream Diary）"""
        entries = self.dreaming_parser.parse_dreams_md(path)
        for entry in entries:
            self._write_to_l2(
                content=entry.summary,
                source_type="dreaming_diary",
                date=entry.date,
                tags=["dreaming", "diary"] + entry.themes
            )
        
        logger.info(f"[Dreaming] 捕获 Dream Diary，{len(entries)} 条目")
    
    def _write_to_l2(self, content: str, source_type: str, date: str, tags: List[str]):
        """写入 L2 情景记忆（增强版）"""
        # 复用现有的 L2 写入逻辑
        episodic_dir = self.agent_dir / "facts" / "episodic"
        episodic_dir.mkdir(parents=True, exist_ok=True)
        
        record = {
            "type": source_type,
            "date": date,
            "content": content,
            "tags": tags,
            "captured_at": datetime.now().isoformat()
        }
        
        filename = episodic_dir / f"dreaming_{date}_{source_type}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(record, f, ensure_ascii=False, indent=2)
```

### 4.3 配置变更：无

> 方案 B 完全复用现有 OpenClaw 配置（方案 A 的配置），无需额外配置。

---

## 5. 方案 C：融合 Dreaming 评分模型（v6.5 考虑）

### 5.1 OpenClaw Deep Ranking Signals

| 信号 | 权重 | Anima 对应模块 |
|------|------|---------------|
| Frequency | 0.24 | `pattern_tracker.py`（出现频率） |
| Relevance | 0.30 | `relevance`（检索质量） |
| Query diversity | 0.15 | `session_scanner.py`（上下文多样性） |
| Recency | 0.15 | `temporal_filter.py`（时效性） |
| Consolidation | 0.10 | `distill_engine.py`（巩固强度） |
| Conceptual richness | 0.06 | `palace_classifier.py`（概念密度） |

### 5.2 融入 promotion_engine.py

```python
# ─── promotion_engine.py 新增 ─────────────────────────────────────

# OpenClaw Deep Ranking 信号权重（可配置）
DREAMING_SIGNALS = {
    "frequency": 0.24,
    "relevance": 0.30,
    "query_diversity": 0.15,
    "recency": 0.15,
    "consolidation": 0.10,
    "conceptual_richness": 0.06
}

class PromotionEngine:
    # ... 现有代码 ...
    
    def calculate_dreaming_score(self, entry: LearningEntry) -> float:
        """借鉴 OpenClaw 的 6 维加权评分"""
        signals = {
            "frequency": self._calc_frequency(entry),
            "relevance": self._calc_relevance(entry),
            "query_diversity": self._calc_diversity(entry),
            "recency": self._calc_recency(entry),
            "consolidation": self._calc_consolidation(entry),
            "conceptual_richness": self._calc_conceptual(entry)
        }
        
        # 加权求和
        score = sum(
            signals[key] * DREAMING_SIGNALS[key] 
            for key in DREAMING_SIGNALS
        )
        
        return min(1.0, max(0.0, score))
    
    def _calc_frequency(self, entry) -> float:
        """计算频率得分"""
        # 复用 pattern_tracker 的数据
        pattern = self.pattern_tracker.get_pattern(entry.content)
        return min(1.0, pattern.occurrences / 10.0) if pattern else 0.0
    
    # ... 其他 _calc_* 方法 ...
```

---

## 6. 测试方案

### 6.1 单元测试

```python
# tests/test_dreaming_parser.py

def test_parse_deep_file():
    parser = DreamingParser()
    
    # 模拟 Deep Sleep 文件内容
    test_content = """
## Deep Sleep

Promoted 3 entries:

- 重要决策：采用三阶段记忆架构
- 技术选型：PostgreSQL + Redis
- 用户反馈：启动速度需要优化

Themes: architecture, database, performance
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
        f.write(test_content)
        f.flush()
        
        entry = parser.parse_deep_file(Path(f.name))
        
        assert entry.phase == "deep"
        assert len(entry.promoted_items) == 3
        assert "architecture" in entry.themes
```

### 6.2 集成测试

```bash
# 1. 手动触发 OpenClaw dreaming
openclaw memory promote --apply

# 2. 检查输出文件
ls memory/dreaming/deep/

# 3. 检查 Anima L2 捕获
cat ~/.anima/{agent}/facts/episodic/dreaming_*.json
```

---

## 7. 里程碑

| 阶段 | 行动 | 交付物 | 预计工时 |
|------|------|--------|---------|
| **M1** | 方案 A 实施 + 验证 | openclaw.json 配置 | 0.5h |
| **M2** | 方案 B 编码 + 测试 | dreaming_parser.py + memory_watcher.py | 2h |
| **M3** | 方案 C 设计（可选） | 评分模型融合设计文档 | 2h |

---

## 8. 风险与应对

| 风险 | 影响 | 应对 |
|------|------|------|
| OpenClaw dreaming 输出格式变化 | Parser 失效 | 版本锁定 + 灰度捕获 |
| DREAMS.md 写入频繁 | L2 存储膨胀 | 频率限制 + 去重 |
| Deep 阶段无输出 | 功能空转 | 增加日志 + 监控 |

---

## 9. 附录

### 9.1 参考文档

- OpenClaw Dreaming: `/usr/lib/node_modules/openclaw/docs/concepts/dreaming.md`
- OpenClaw Memory: `/usr/lib/node_modules/openclaw/docs/concepts/memory.md`

### 9.2 相关文件

| 文件 | 路径 |
|------|------|
| memory_watcher.py | `anima-aios/core/memory_watcher.py` |
| promotion_engine.py | `anima-aios/core/promotion_engine.py` |
| dreaming_parser.py | `anima-aios/core/dreaming_parser.py`（新增） |

---

**待评审事项：**
1. 方案 B 中 DREAMS.md 解析逻辑是否足够健壮？
2. 方案 C 的评分模型融合是否放入 v6.5？
