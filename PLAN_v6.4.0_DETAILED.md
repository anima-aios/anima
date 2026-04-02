# Anima AIOS - v6.4.0 详细设计文档

**版本**：v6.4.0
**创建日期**：2026-04-02
**创建人**：清禾
**状态**：详细设计中

---

## 📋 功能总览

| # | 功能 | 优先级 | 来源 | 文件 |
|---|------|--------|------|------|
| 1 | 5 步压缩流程 | P0 | ContextCompressor | `core/memory_compressor.py` |
| 2 | 冷启动快照 | P0 | ContextCompressor | `core/cold_start_snapshot.py` |
| 3 | Recurring Pattern Detection | P0 | self-improving-agent | `learnings/patterns/` |
| 4 | Promotion Decision Tree | P0 | self-improving-agent | `core/promotion_engine.py` |
| 5 | 每日任务自动生成 | P0 | v6.3.0 缺口 | `core/daily_quest_generator.py` |
| 6 | 去重检测 | P1 | ContextCompressor | `core/dedupe_engine.py` |
| 7 | 时效性过滤 | P1 | ContextCompressor | `core/temporal_filter.py` |
| 8 | Token 估算报告 | P1 | ContextCompressor | `metrics/token_report.py` |
| 9 | LLM 批量协同 | P1 | 心智矩阵 | `core/llm_queue.py` |
| 10 | 健康监控仪表盘 | P1 | 心智矩阵 | `metrics/health_dashboard.py` |

---

## 功能 1：5 步压缩流程

**文件**：`core/memory_compressor.py`

### 1.1 设计目标

将长文本压缩至原体积的 20-40%，同时保留核心信息。

### 1.2 压缩流程

```
输入文本
  ↓
┌─────────────────────────────────────────────┐
│  Step 1: 分块（Chunk）                      │
│  - 按语义段落分块                           │
│  - 最大块大小：1000 tokens                  │
│  - 重叠窗口：100 tokens（保持上下文）        │
└─────────────────┬───────────────────────────┘
                  ↓
┌─────────────────────────────────────────────┐
│  Step 2: 去重（Dedupe）                     │
│  - TF-IDF 计算相似度                       │
│  - 相似度 > 0.85 的块合并                  │
│  - 保留信息量最大的块                      │
└─────────────────┬───────────────────────────┘
                  ↓
┌─────────────────────────────────────────────┐
│  Step 3: 过滤（Filter）                     │
│  - 时效性标记（30天前标记为过时）           │
│  - 低价值过滤（重复<3次的临时性内容）       │
│  - 隐私过滤（敏感信息打码）                 │
└─────────────────┬───────────────────────────┘
                  ↓
┌─────────────────────────────────────────────┐
│  Step 4: 提炼（Distill）                    │
│  - LLM 压缩（调用本地模型）                │
│  - 保留：决策、问题、解决方案、关键代码     │
│  - 丢弃：寒暄、重复讨论、中间过程           │
└─────────────────┬───────────────────────────┘
                  ↓
┌─────────────────────────────────────────────┐
│  Step 5: 输出（Output）                     │
│  - 重组为紧凑格式                          │
│  - 添加元数据（原始长度、压缩比、时间戳）   │
│  - 返回结构化结果                          │
└─────────────────────────────────────────────┘
                  ↓
压缩后文本
```

### 1.3 API 设计

```python
class MemoryCompressor:
    """5 步压缩流程"""
    
    def compress(
        self,
        text: str,
        level: str = "medium",  # light, medium, aggressive
        content_type: str = "auto"  # auto, chat, code, log, text
    ) -> CompressResult:
        """
        压缩文本
        
        Args:
            text: 输入文本
            level: 压缩级别
                - light: 去掉空行和注释，保留所有内容
                - medium: 去噪音 + 摘要 + 去重（默认）
                - aggressive: 只保留核心信息
            content_type: 内容类型
                - auto: 自动检测
                - chat: 对话
                - code: 代码
                - log: 日志
                - text: 文本
        
        Returns:
            CompressResult:
                - compressed_text: str
                - original_length: int
                - compressed_length: int
                - compression_ratio: float
                - chunks_count: int
                - deduped_count: int
                - metadata: dict
        """
    
    def compress_streaming(
        self,
        text: str,
        level: str = "medium",
        callback: callable = None  # 进度回调
    ) -> Generator[dict, None, None]:
        """流式压缩，返回每步结果"""
    
    def analyze_potential(self, text: str) -> dict:
        """分析压缩潜力，返回预估压缩比"""
```

### 1.4 数据结构

```python
@dataclass
class CompressResult:
    original_text: str
    compressed_text: str
    original_length: int  # 字符数
    compressed_length: int
    compression_ratio: float  # 0.0-1.0，越小压缩越多
    chunks_count: int
    deduped_pairs: int  # 合并了多少对重复
    filtered_count: int
    metadata: dict = field(default_factory=dict)

@dataclass
class Chunk:
    id: str
    content: str
    start_pos: int
    end_pos: int
    tokens: int
    importance: float  # 0.0-1.0
    is_expired: bool = False
    duplicate_of: Optional[str] = None
```

### 1.5 压缩级别说明

| 级别 | 适用场景 | 压缩比 | 保留内容 |
|------|---------|--------|---------|
| light | 代码、配置文件 | 30-50% | 全部内容，只删空行注释 |
| medium | 对话、文档 | 20-30% | 决策+关键信息 |
| aggressive | 超长对话、日志 | 10-20% | 极简摘要 |

### 1.6 验收标准

- [ ] 压缩率 60-80%（medium 级别下）
- [ ] 决策、问题、解决方案 100% 保留
- [ ] 压缩速度 < 5 秒/万字
- [ ] 内存占用 < 100MB

---

## 功能 2：冷启动快照

**文件**：`core/cold_start_snapshot.py`

### 2.1 设计目标

生成压缩版的启动上下文快照，使冷启动时 Token 注入减少 50%+。

### 2.2 快照内容

```
冷启动快照包含：
├── SOUL.md 摘要版（关键行为准则，<500 tokens）
├── 最近 3 条关键记忆（<300 tokens）
├── 当前进行中的任务（<200 tokens）
├── 待处理的学习提醒（<100 tokens）
└── 快捷命令参考（<100 tokens）
    
总计：<1200 tokens（vs 原来 3000-5000 tokens）
```

### 2.3 API 设计

```python
class ColdStartSnapshot:
    """冷启动快照生成器"""
    
    def __init__(self, facts_base: str):
        self.facts_base = Path(facts_base)
    
    def generate_snapshot(self, agent_name: str) -> Snapshot:
        """
        生成冷启动快照
        
        Returns:
            Snapshot:
                - content: str  # 压缩后的启动上下文
                - token_count: int
                - generated_at: datetime
                - sources: list[str]  # 来源文件列表
        """
    
    def update_snapshot(self, agent_name: str, force: bool = False):
        """
        更新快照（仅当日内容变化时自动更新）
        
        Args:
            force: 强制更新
        """
    
    def get_snapshot(self, agent_name: str) -> Optional[Snapshot]:
        """获取已生成的快照"""
    
    def invalidate(self, agent_name: str):
        """使快照失效，下次启动时重新生成"""
```

### 2.4 快照更新机制

- **自动更新**：当源文件（SOUL.md、记忆文件）发生变化时
- **定时更新**：每天 04:00 强制更新
- **手动更新**：用户调用 `invalidate()` 后下次启动时更新

### 2.5 验收标准

- [ ] 冷启动 Token 减少 50%+
- [ ] 快照生成时间 < 10 秒
- [ ] 关键行为准则 100% 保留

---

## 功能 3：Recurring Pattern Detection

**文件**：`learnings/patterns/` + `core/pattern_tracker.py`

### 3.1 设计目标

追踪反复出现的问题/模式，用 `Recurrence-Count` 和 `Pattern-Key` 量化。

### 3.2 Pattern-Key 格式

```
{category}.{action}.{detail}

示例：
- coding.sed_safety          # sed 批量替换安全问题
- workflow.cr_skip            # 跳过 Code Review
- memory.duplicate_write      # 重复写入记忆
- api.rate_limit              # API 速率限制
```

### 3.3 数据结构

```python
@dataclass
class RecurringPattern:
    pattern_key: str           # PAT-20260402-001 格式
    name: str                  # 人类可读名称
    category: str              # coding, workflow, memory, api
    description: str           # 问题描述
    
    recurrence_count: int = 1
    first_seen: str           # ISO 日期
    last_seen: str            # ISO 日期
    
    affected_files: list[str] = field(default_factory=list)
    examples: list[str] = field(default_factory=list)  # 具体案例
    
    status: str = "active"    # active, resolved, monitoring
    resolution: Optional[str] = None
    
    metadata: dict = field(default_factory=dict)

@dataclass
class LearningEntry:
    id: str                   # LRN-YYYYMMDD-XXX
    category: str             # correction, insight, error, best_practice
    priority: str             # low, medium, high, critical
    
    summary: str
    details: str
    suggested_action: str
    
    pattern_key: Optional[str] = None  # 关联的 Pattern-Key
    
    status: str = "pending"   # pending, resolved, promoted
    created_at: str
    updated_at: str
```

### 3.4 追踪流程

```
新 Learning Entry 写入
    ↓
检查是否有相同 Pattern-Key 的已有记录
    ├── Yes → 递增 Recurrence-Count
    │        更新 Last-Seen
    │        添加到 examples
    └── No → 创建新的 RecurringPattern
                设置 Recurrence-Count = 1
                设置 First-Seen = today
    ↓
检查 Recurrence-Count >= 3
    └── Yes → 触发 Promotion 评估
```

### 3.5 存储结构

```
~/.anima/
├── learnings/
│   ├── LEARNINGS.md         # 学习日志
│   ├── ERRORS.md            # 错误日志
│   ├── FEATURE_REQUESTS.md  # 功能请求
│   └── patterns/
│       ├── index.json       # Pattern 索引
│       └── PAT-YYYYMMDD-XXX.json  # 每个 Pattern 的详情
```

### 3.6 API 设计

```python
class PatternTracker:
    """Recurring Pattern 追踪器"""
    
    def __init__(self, learnings_dir: Path):
        self.learnings_dir = learnings_dir
        self.patterns_dir = learnings_dir / "patterns"
    
    def track_learning(self, entry: LearningEntry) -> Optional[RecurringPattern]:
        """
        追踪新学习条目
        
        - 如果有相同 Pattern-Key，更新已有 Pattern
        - 如果没有，创建新 Pattern
        - 返回受影响的 Pattern（如果有）
        """
    
    def get_pattern(self, pattern_key: str) -> Optional[RecurringPattern]:
        """获取指定 Pattern"""
    
    def get_all_patterns(
        self,
        status: Optional[str] = None,
        category: Optional[str] = None
    ) -> list[RecurringPattern]:
        """获取所有 Pattern，支持过滤"""
    
    def resolve_pattern(self, pattern_key: str, resolution: str):
        """标记 Pattern 为已解决"""
    
    def should_promote(self, pattern_key: str) -> bool:
        """判断是否应该 Promote（Recurrence-Count >= 3）"""
```

### 3.7 验收标准

- [ ] 相同 Pattern-Key 能正确合并
- [ ] Recurrence-Count 正确递增
- [ ] Recurrence-Count >= 3 时触发 Promotion 评估

---

## 功能 4：Promotion Decision Tree

**文件**：`core/promotion_engine.py`

### 4.1 设计目标

明确学习条目该 promote 到哪个文件，减少决策犹豫。

### 4.2 Decision Tree

```
学习条目类型判断
    ↓
是行为/风格相关？
    ├── Yes → Promote to SOUL.md
    │        示例：沟通风格、错误响应方式、偏好
    └── No
        ↓
    是工作流/自动化相关？
        ├── Yes → Promote to AGENTS.md
        │        示例：提交流程、CR 流程、发布流程
        └── No
            ↓
        是工具/技术相关？
            ├── Yes → Promote to TOOLS.md
            │        示例：工具使用技巧、API 限制、配置方法
            └── No → Keep in .learnings/
                     标记为 "project_specific"
```

### 4.3 API 设计

```python
class PromotionEngine:
    """Promotion 决策引擎"""
    
    def __init__(self, workspace_dir: Path):
        self.workspace_dir = workspace_dir
    
    def decide_target(self, entry: LearningEntry) -> PromotionDecision:
        """
        决定学习条目该 promote 到哪里
        
        Returns:
            PromotionDecision:
                - target_file: str  # SOUL.md / AGENTS.md / TOOLS.md / None
                - reason: str       # 决策原因
                - confidence: float  # 0.0-1.0
                - suggested_content: str  # 建议写入的内容
        """
    
    def promote(
        self,
        entry: LearningEntry,
        decision: PromotionDecision,
        dry_run: bool = False
    ) -> PromotionResult:
        """
        执行 Promote
        
        Args:
            dry_run: True 则只返回建议，不实际写入
        
        Returns:
            PromotionResult:
                - success: bool
                - file_updated: str
                - content_added: str
        """
    
    def rollback(self, entry_id: str, target_file: str):
        """回滚 Promote（从目标文件移除该条目）"""
```

### 4.4 Promotion 模板

```markdown
## {条目名称}

**来源**：{entry.id}  
**Promoted**：{date}

### 核心要点
{entry.summary}

### 具体指导
{entry.suggested_action}

### 案例
{entry.details}
```

### 4.5 验收标准

- [ ] Decision Tree 分类准确率 > 80%
- [ ] 每个决策都有明确的 reason 说明
- [ ] 支持 dry_run 预览

---

## 功能 5：每日任务自动生成

**文件**：`core/daily_quest_generator.py`

### 5.1 设计目标

每天 04:00 自动生成当日 quests，解决 v6.3.0 观察期发现的自动化缺口。

### 5.2 任务生成逻辑

```python
class DailyQuestGenerator:
    """每日任务自动生成器"""
    
    # 任务模板池
    QUEST_TEMPLATES = {
        "understanding": [
            {"id": "read_doc", "title": "阅读 1 篇文档", "exp": 5},
            {"id": "write_fact", "title": "记录 1 条知识", "exp": 3},
        ],
        "application": [
            {"id": "use_tool", "title": "使用 1 个工具", "exp": 5},
            {"id": "complete_task", "title": "完成 1 个任务", "exp": 30},
        ],
        "creation": [
            {"id": "create_file", "title": "创建 1 个文件", "exp": 10},
            {"id": "write_code", "title": "编写 100 行代码", "exp": 20},
        ],
        "metacognition": [
            {"id": "self_reflect", "title": "完成自反思", "exp": 15},
            {"id": "review_learnings", "title": "回顾学习记录", "exp": 5},
        ],
        "collaboration": [
            {"id": "share_knowledge", "title": "分享 1 条知识", "exp": 10},
            {"id": "help_peer", "title": "协助同伴", "exp": 15},
        ]
    }
    
    def generate_daily_quests(self, agent_name: str, date: str) -> list[Quest]:
        """
        生成每日任务
        
        策略：
        1. 读取昨日任务完成情况
        2. 识别薄弱维度（分数最低的维度）
        3. 薄弱维度加权（多生成相关任务）
        4. 补充随机任务（保持多样性）
        5. 确保总 EXP 合理（50-100 之间）
        """
    
    def save_quests(self, quests: list[Quest], date: str):
        """保存任务到 daily_quests/{date}.json"""
    
    def check_and_generate(self, agent_name: str):
        """检查并生成（如果当天还未生成）"""
```

### 5.3 Quest 数据结构

```python
@dataclass
class Quest:
    id: str
    title: str
    description: str
    dimension: str          # understanding/application/creation/metacognition/collaboration
    exp_reward: int
    
    target_count: int = 1
    current_count: int = 0
    
    check_method: str      # count_facts / count_searches / count_completed_tasks
    icon: str = "📋"
    
    completed: bool = False
    completed_at: Optional[str] = None
```

### 5.4 Cron 配置

```bash
# 每天 04:00 执行
0 4 * * * cd ~/.anima && python3 -m core.daily_quest_generator --check-all
```

### 5.5 验收标准

- [ ] 每天 04:00 自动生成 quests
- [ ] 薄弱维度任务加权生成
- [ ] 任务总数 3-5 个，总 EXP 50-100

---

## 功能 6：去重检测（TF-IDF）

**文件**：`core/dedupe_engine.py`

### 6.1 设计目标

使用 TF-IDF 算法检测相似内容，合并重复块。

### 6.2 算法流程

```
输入：Chunk 列表
  ↓
Step 1: TF 计算
  - 每个 chunk 内词频
  ↓
Step 2: IDF 计算
  - 整个语料库的逆文档频率
  ↓
Step 3: TF-IDF 向量化
  - 每个 chunk 的 TF-IDF 向量
  ↓
Step 4: 相似度计算
  - 余弦相似度
  - similarity(chunk_i, chunk_j)
  ↓
Step 5: 合并决策
  - similarity > 0.85 → 合并
  - 保留信息量最大的 chunk
  ↓
输出：去重后的 Chunk 列表
```

### 6.3 API 设计

```python
class DedupeEngine:
    """TF-IDF 去重引擎"""
    
    def __init__(self, threshold: float = 0.85):
        self.threshold = threshold  # 相似度阈值
    
    def find_duplicates(self, chunks: list[Chunk]) -> list[DuplicateGroup]:
        """
        找出重复的 chunk 组
        
        Returns:
            list[DuplicateGroup]:
                - representative: Chunk  # 要保留的 chunk
                - duplicates: list[Chunk]  # 要删除的 chunk
                - similarity: float
        """
    
    def merge_chunks(
        self,
        chunks: list[Chunk],
        duplicates: list[DuplicateGroup]
    ) -> list[Chunk]:
        """
        合并重复 chunk
        
        策略：
        - 保留 importance 最高的 chunk
        - 将其他 chunk 的内容摘要合并到保留 chunk
        """
    
    def dedupe(self, chunks: list[Chunk]) -> DedupResult:
        """
        完整去重流程
        
        Returns:
            DedupResult:
                - chunks: list[Chunk]  # 去重后的 chunks
                - groups_count: int   # 合并了多少组
                - removed_count: int  # 删除了多少个
        """
```

### 6.4 验收标准

- [ ] 去重率 > 70%
- [ ] 保留 chunk 信息完整
- [ ] 性能：1000 chunks < 2 秒

---

## 功能 7：时效性过滤

**文件**：`core/temporal_filter.py`

### 7.1 设计目标

标记过时信息（30 天前），优先保留近期内容。

### 7.2 过滤规则

| 时间范围 | 保留策略 | 说明 |
|---------|---------|------|
| 7 天内 | 100% 保留 | 最新内容 |
| 8-30 天 | 重要性筛选 | 按 importance 分数保留 |
| 31-90 天 | 极度精简 | 只保留极高 importance (>0.8) |
| 90 天以上 | 可归档 | 移至归档区，不进入上下文 |

### 7.3 API 设计

```python
class TemporalFilter:
    """时效性过滤器"""
    
    def __init__(
        self,
        recent_days: int = 7,
        normal_days: int = 30,
        archive_days: int = 90
    ):
        self.recent_days = recent_days
        self.normal_days = normal_days
        self.archive_days = archive_days
    
    def filter(self, chunks: list[Chunk]) -> FilterResult:
        """
        时效性过滤
        
        Returns:
            FilterResult:
                - kept: list[Chunk]  # 保留的 chunks
                - archived: list[Chunk]  # 归档的 chunks
                - removed: list[Chunk]  # 删除的 chunks
                - reason: dict  # 每个 chunk 的处理原因
        """
    
    def get_age_score(self, chunk: Chunk) -> float:
        """
        计算时间衰减分数
        
        0.0-1.0，越新越接近 1.0
        """
    
    def should_keep(self, chunk: Chunk, importance_threshold: float = 0.5) -> bool:
        """判断 chunk 是否应该保留"""
```

### 7.4 验收标准

- [ ] 7 天内内容 100% 保留
- [ ] 90 天以上内容正确归档
- [ ] 过滤决策可解释（有 reason 字段）

---

## 功能 8：Token 估算报告

**文件**：`metrics/token_report.py`

### 8.1 设计目标

提供压缩前后的 Token 用量可视化。

### 8.2 报告内容

```markdown
# Token 用量报告

**生成时间**：2026-04-02 19:00:00
**Agent**：清禾

## 📊 概览

| 指标 | 压缩前 | 压缩后 | 节省 |
|------|--------|--------|------|
| 字符数 | 15,234 | 3,047 | 80% |
| Token 估算 | 4,500 | 900 | 80% |
| 费用估算 | ¥0.135 | ¥0.027 | ¥0.108 |

## 📈 趋势（近 7 天）

| 日期 | 总 Token | 节省率 |
|------|---------|--------|
| 04-01 | 4,200 | 78% |
| 04-02 | 4,500 | 80% |

## 💰 费用节省（本月）

- 本月累计节省：约 ¥3.5
- 预计本月总费用：¥4.5（vs 原来 ¥8.0）
```

### 8.3 API 设计

```python
class TokenReport:
    """Token 用量报告生成器"""
    
    def generate_report(
        self,
        agent_name: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> TokenReport:
        """生成报告"""
    
    def estimate_tokens(self, text: str) -> int:
        """估算 Token 数量（简单版：中文 2 字符 ≈ 1 Token）"""
    
    def save_report(self, report: TokenReport, output_path: Path):
        """保存报告到文件"""
    
    def get_daily_stats(self, agent_name: str, date: str) -> DailyStats:
        """获取每日统计"""
```

### 8.4 验收标准

- [ ] 显示压缩前后对比
- [ ] 费用估算准确
- [ ] 支持历史查询

---

## 功能 9：LLM 批量协同

**文件**：`core/llm_queue.py`

### 9.1 设计目标

统一 LLM 请求队列，批量处理减少 API 调用次数（节省 60-77%）。

### 9.2 队列机制

```
单次请求模式（原来）：
Request A → API → Response A
Request B → API → Response B
Request C → API → Response C
（共 3 次 API 调用）

批量模式（现在）：
Request A ─┐
Request B ─┼→ 批量打包 → API → 批量响应
Request C ─┘
（共 1 次 API 调用）
```

### 9.3 API 设计

```python
class LLMQueue:
    """LLM 批量请求队列"""
    
    def __init__(
        self,
        batch_size: int = 10,  # 每批处理数量
        max_wait_ms: int = 1000,  # 最大等待时间
        max_retries: int = 3
    ):
        self.queue = asyncio.Queue()
        self.batch_size = batch_size
        self.max_wait_ms = max_wait_ms
    
    async def request(
        self,
        prompt: str,
        model: str = "default",
        temperature: float = 0.7
    ) -> str:
        """
        发起请求（异步，自动批量）
        """
    
    async def _process_batch(self):
        """
        内部：处理批量请求
        - 收集 batch_size 个请求或超时
        - 打包成一个批量请求
        - 分拆响应
        """
    
    def get_stats(self) -> QueueStats:
        """
        获取队列统计
        
        Returns:
            QueueStats:
                - pending_count: int
                - avg_wait_ms: float
                - today_api_calls: int
                - today_tokens: int
        """
```

### 9.4 验收标准

- [ ] API 调用次数减少 60%+
- [ ] 响应时间可接受（批量等待 < 1 秒）
- [ ] 错误处理正确（单请求失败不影响其他）

---

## 功能 10：健康监控仪表盘

**文件**：`metrics/health_dashboard.py`

### 10.1 设计目标

实时显示系统健康状态（0-100 分）。

### 10.2 健康指标

| 指标 | 权重 | 计算方式 |
|------|------|---------|
| 记忆完整性 | 25% | 记忆文件数量 vs 预期 |
| 响应速度 | 20% | 平均响应时间 |
| 错误率 | 25% | 24h 内错误数 |
| 学习进度 | 15% | 任务完成率 |
| 活跃度 | 15% | 24h 内操作次数 |

### 10.3 API 设计

```python
class HealthDashboard:
    """健康监控仪表盘"""
    
    def __init__(self, facts_base: Path):
        self.facts_base = facts_base
    
    def calculate_health_score(self, agent_name: str) -> HealthScore:
        """
        计算健康分数
        
        Returns:
            HealthScore:
                - total_score: float  # 0-100
                - grade: str  # A/B/C/D/F
                - metrics: dict  # 各维度分数
                - issues: list[str]  # 发现的问题
                - suggestions: list[str]  # 改进建议
        """
    
    def generate_dashboard(self, agent_name: str) -> str:
        """
        生成可视化仪表盘（文本版）
        """
    
    def check_health(self, agent_name: str) -> bool:
        """
        快速检查是否健康（分数 >= 60）
        """
```

### 10.4 仪表盘输出示例

```
╔══════════════════════════════════════════════════╗
║  🏥 Anima 健康仪表盘 — 清禾                      ║
╠══════════════════════════════════════════════════╣
║                                                  ║
║   综合评分：78/100  📊 等级：B 良好            ║
║   ████████████████████░░░░░░░░                 ║
║                                                  ║
║   ├─ 记忆完整性  ████████████████░░  85/100   ║
║   ├─ 响应速度    ██████████████░░░░░  75/100   ║
║   ├─ 错误率      █████████████████░░  80/100   ║
║   ├─ 学习进度    ████████░░░░░░░░░░░  65/100   ║
║   └─ 活跃度      █████████████████░░  82/100   ║
║                                                  ║
║   ⚠️ 发现问题：                                   ║
║   • 昨日任务完成率仅 60%                         ║
║   • 记忆搜索次数偏低                             ║
║                                                  ║
║   💡 建议：                                      ║
║   • 完成今日 3 个每日任务                         ║
║   • 尝试使用 memory_search 工具检索知识           ║
║                                                  ║
╚══════════════════════════════════════════════════╝
```

### 10.5 验收标准

- [ ] 健康分数 0-100 正确计算
- [ ] 各指标权重合理
- [ ] 问题和建议有实际意义

---

## 📁 目录结构

```
~/.anima/
├── core/
│   ├── memory_compressor.py      # 功能 1
│   ├── cold_start_snapshot.py    # 功能 2
│   ├── pattern_tracker.py        # 功能 3
│   ├── promotion_engine.py       # 功能 4
│   ├── daily_quest_generator.py  # 功能 5
│   ├── dedupe_engine.py          # 功能 6
│   ├── temporal_filter.py        # 功能 7
│   └── llm_queue.py              # 功能 9
├── metrics/
│   ├── token_report.py           # 功能 8
│   └── health_dashboard.py       # 功能 10
├── learnings/
│   ├── LEARNINGS.md
│   ├── ERRORS.md
│   ├── FEATURE_REQUESTS.md
│   └── patterns/
│       ├── index.json
│       └── PAT-*.json
└── snapshots/
    └── {agent_name}/
        └── cold_start.json
```

---

## 🔗 依赖关系

```
功能 1（压缩流程）
    ├── 功能 6（去重引擎）← 依赖
    └── 功能 7（时效性过滤）← 依赖

功能 3（Recurring Pattern）
    └── 功能 4（Promotion）← 依赖

功能 5（每日任务自动生成）
    └── ProactiveWorkSystem（v6.3.0）← 依赖
```

---

## 📅 开发顺序

1. **功能 3 → 功能 4**（Pattern → Promotion，依赖简单）
2. **功能 5**（每日任务，与其他功能独立）
3. **功能 1**（压缩流程，核心功能）
4. **功能 6 → 功能 7**（依赖功能 1）
5. **功能 8 → 功能 10**（指标工具，独立）
6. **功能 9**（LLM 队列，可能涉及外部依赖）

---

_最后更新：2026-04-02_
_创建人：清禾_
_状态：详细设计中_
