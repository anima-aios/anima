# Anima AIOS v6.5.0 Release Notes

**发布日期：** 2026-04-07
**版本主题：** 统一记忆引擎（Hindsight 架构吸收）
**作者：** 清禾
**审查：** 待枢衡 CR

---

## 🎯 核心变更

### 新增：`core/memory/` 统一记忆引擎（8 个文件，~2200 行）

基于 Hindsight（vectorize-io）仿生认知记忆系统吸收，实现四层记忆网络 + 多路融合检索。

| 文件 | 功能 | 行数 |
|------|------|------|
| `memory_engine.py` | AnimaMemoryEngine — retain/recall/reflect 统一接口 | ~624 |
| `storage.py` | AnimaDB — SQLite 统一存储（6 张表） | ~414 |
| `vector_store.py` | AnimaVectorStore — Qdrant 本地向量检索（可选） | ~252 |
| `rrf_fusion.py` | RRF 多路融合排序算法 | ~122 |
| `entity_resolver_lite.py` | 轻量实体消解（精确/别名/模糊） | ~141 |
| `link_expansion_lite.py` | 图遍历（实体/语义/因果关系） | ~301 |
| `fact_extraction_prompts.py` | LLM 事实提取 Prompt | ~133 |
| `observation_merge_prompts.py` | Observation 合并 Prompt | ~121 |

### 三大核心接口

```python
engine = AnimaMemoryEngine(agent_id="清禾")

# Retain：对话 → 结构化记忆
ids = engine.retain("Alice works at Google and likes Python")

# Recall：自然语言查询
results = engine.recall("What does Alice do?")

# Reflect：Agentic Loop 推理
answer = engine.reflect("What do we know about Alice?")
```

### 修复：vector_store.py 可选依赖降级

- **问题：** 硬依赖 `qdrant_client`，未安装时整个 memory 模块加载失败
- **修复：** 改为 optional import + 降级模式（所有写入静默跳过，所有查询返回空列表）
- **影响：** 未安装 qdrant 时仍可使用 SQLite 全文检索，只是没有向量语义搜索

---

## 📊 测试

| 测试套件 | 数量 | 状态 |
|----------|------|------|
| v6.5 core/memory 单元测试 | 31 | ✅ 全部通过 |
| v6.4 及之前的回归测试 | 263 | ✅ 通过 |
| v6.3 异步测试 | 18 | ⚠️ 需要 pytest-asyncio |

---

## 🔧 技术栈

- **LLM:** gemma4:26b（Ollama，180s timeout）
- **Embedding:** nomic-embed-text 768d（Ollama）
- **Storage:** SQLite WAL 模式（零配置）
- **Vectors:** Qdrant 本地文件模式（零服务，可选）
- **外部硬依赖：** 无（qdrant_client 和 watchdog 均为可选）

---

## 📋 已知限制

1. retain 需要本地 Ollama 服务运行（LLM 事实提取）
2. 向量检索需要安装 qdrant_client（`pip install qdrant-client`）
3. retain Hook 集成（对话后自动触发）尚未实现，计划 v6.6

---

## 🔄 升级指南

从 v6.4.0 升级：
1. 无破坏性变更，直接更新代码即可
2. 可选安装向量检索：`pip install qdrant-client`
3. 确保 Ollama 服务运行（retain/reflect 需要）

---

## 📝 吸收来源

- **Hindsight**（vectorize-io，MIT License）— 四层记忆网络、Retain/Recall/Reflect、Observation 合并
- **M-FLOW**（参考）— Bundle Search 图路由思想、证据链评分

详细吸收报告：
- `docs/roadmap-extra/HINDSIGHT-absorption-report.md`
- `docs/roadmap-extra/M-FLOW-absorption-report-v2.md`
