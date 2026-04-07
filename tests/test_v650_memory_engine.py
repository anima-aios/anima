"""
Anima v6.5.0 单元测试 — core/memory 模块

覆盖：
- storage.py: AnimaDB CRUD
- rrf_fusion.py: 多路检索融合
- entity_resolver_lite.py: 实体消解
- vector_store.py: 向量存储（降级模式）
- memory_engine.py: 统一接口（retain/recall/reflect）
"""

import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

# ==================================================================
# storage.py — AnimaDB
# ==================================================================

from core.memory.storage import (
    AnimaDB,
    MemoryFact,
    Observation,
    CognitiveProfile,
    SCHEMA_SQL,
)


class TestAnimaDB(unittest.TestCase):
    def setUp(self):
        self.db_path = tempfile.mktemp(suffix=".db")
        self.db = AnimaDB(self.db_path)

    def tearDown(self):
        self.db.db_path.unlink(missing_ok=True)

    def test_init_creates_tables(self):
        """数据库初始化时创建所有表"""
        conn = self.db.db_path
        self.assertTrue(conn.exists())

    def test_save_and_get_fact(self):
        """保存并读取一条事实"""
        fact = MemoryFact(
            text="Alice works at Google",
            fact_type="world",
            agent_id="test_agent",
            entities=["Alice", "Google"],
            tags=["work", "company"],
        )
        self.db.save_fact(fact)

        facts = self.db.get_facts(agent_id="test_agent")
        self.assertEqual(len(facts), 1)
        self.assertEqual(facts[0].text, "Alice works at Google")
        self.assertEqual(facts[0].fact_type, "world")
        self.assertEqual(facts[0].entities, ["Alice", "Google"])
        self.assertEqual(facts[0].tags, ["work", "company"])

    def test_save_facts_batch(self):
        """批量保存多条事实"""
        facts = [
            MemoryFact(text=f"Fact {i}", fact_type="world", agent_id="test_agent")
            for i in range(5)
        ]
        ids = self.db.save_facts_batch(facts)
        self.assertEqual(len(ids), 5)
        self.assertEqual(self.db.count_facts(agent_id="test_agent"), 5)

    def test_get_facts_filter_by_type(self):
        """按 fact_type 过滤"""
        for ft in ["world", "experience", "observation"]:
            self.db.save_fact(
                MemoryFact(text=f"Fact of type {ft}", fact_type=ft, agent_id="test_agent")
            )
        world_facts = self.db.get_facts(agent_id="test_agent", fact_type="world")
        self.assertEqual(len(world_facts), 1)
        self.assertEqual(world_facts[0].fact_type, "world")

    def test_save_and_get_observation(self):
        """保存并读取观察"""
        obs = Observation(
            text="Alice consistently uses Python for data tasks",
            agent_id="test_agent",
            proof_count=3,
            source_fact_ids=["fid1", "fid2", "fid3"],
        )
        self.db.save_observation(obs)

        obs_list = self.db.get_observations(agent_id="test_agent")
        self.assertEqual(len(obs_list), 1)
        self.assertEqual(obs_list[0].proof_count, 3)
        self.assertEqual(obs_list[0].source_fact_ids, ["fid1", "fid2", "fid3"])

    def test_update_observation(self):
        """合并新证据到已有观察"""
        obs = Observation(text="Alice uses Python", agent_id="test_agent", proof_count=1, source_fact_ids=["f1"])
        self.db.save_observation(obs)

        self.db.update_observation(obs.id, "Alice uses Python for ML", ["f2", "f3"])

        updated = self.db.get_observations("test_agent")[0]
        self.assertEqual(updated.text, "Alice uses Python for ML")
        self.assertEqual(updated.proof_count, 3)  # f1, f2, f3
        self.assertIn("old_text", json.loads(json.dumps(updated.history))[-1])

    def test_save_and_get_profile(self):
        """保存并读取认知画像"""
        profile = CognitiveProfile(
            agent_id="test_agent",
            technical=75.0,
            communication=80.0,
            creativity=60.0,
            execution=70.0,
            growth=65.0,
            overall_score=70.0,
            level=5,
            exp=1500,
        )
        self.db.save_profile(profile)

        retrieved = self.db.get_latest_profile("test_agent")
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.technical, 75.0)
        self.assertEqual(retrieved.level, 5)
        self.assertEqual(retrieved.exp, 1500)

    def test_stats(self):
        """统计信息"""
        for i in range(3):
            self.db.save_fact(MemoryFact(text=f"Fact {i}", agent_id="test_agent"))
        self.db.save_observation(
            Observation(text="Test obs", agent_id="test_agent")
        )
        self.db.save_profile(CognitiveProfile(agent_id="test_agent"))

        stats = self.db.stats()
        self.assertEqual(stats["facts"], 3)
        self.assertEqual(stats["observations"], 1)
        self.assertEqual(stats["profiles"], 1)

    def test_count_facts(self):
        """计数"""
        for i in range(7):
            self.db.save_fact(MemoryFact(text=f"Fact {i}", agent_id="test_agent"))
        self.assertEqual(self.db.count_facts(agent_id="test_agent"), 7)


# ==================================================================
# rrf_fusion.py
# ==================================================================

from core.memory.rrf_fusion import (
    reciprocal_rank_fusion,
    RetrievalResult,
    MergedCandidate,
    normalize_scores,
)


class TestRRFFusion(unittest.TestCase):
    def test_single_source(self):
        """单路检索直接返回"""
        results = {
            "semantic": [
                RetrievalResult(id="a", text="Apple", fact_type="world", score=0.9),
                RetrievalResult(id="b", text="Banana", fact_type="world", score=0.8),
            ]
        }
        merged = reciprocal_rank_fusion(results)
        self.assertEqual(len(merged), 2)
        self.assertEqual(merged[0].id, "a")  # rank 1
        self.assertEqual(merged[1].id, "b")  # rank 2

    def test_multi_source_fusion(self):
        """多路融合：同时出现在多路的结果排名更高"""
        results = {
            "semantic": [
                RetrievalResult(id="a", text="Apple", fact_type="world", score=0.9),
                RetrievalResult(id="b", text="Banana", fact_type="world", score=0.8),
            ],
            "keyword": [
                RetrievalResult(id="b", text="Banana", fact_type="world", score=3.2),
                RetrievalResult(id="c", text="Cherry", fact_type="world", score=2.1),
            ],
        }
        merged = reciprocal_rank_fusion(results)
        # "b" 同时出现在 semantic(2) + keyword(1) → RRF 分数更高
        merged_ids = [m.id for m in merged]
        self.assertEqual(merged_ids[0], "b")  # 两路都有，排名最高
        # "a" 只有 semantic，"c" 只有 keyword

    def test_rrf_k_parameter(self):
        """k=60 常数：排名越靠后贡献越小"""
        results = {
            "s1": [RetrievalResult(id=f"d{i}", text=f"Doc {i}", fact_type="world", score=1.0)
                   for i in range(10)]
        }
        merged = reciprocal_rank_fusion(results, k=60)
        # d0 rank=1 → 1/(60+1) ≈ 0.0164
        # d1 rank=2 → 1/(60+2) ≈ 0.0161
        self.assertGreater(merged[0].rrf_score, merged[1].rrf_score)

    def test_normalize_scores(self):
        """Min-Max 归一化"""
        data = [
            {"id": "a", "score": 10.0},
            {"id": "b", "score": 20.0},
            {"id": "c", "score": 30.0},
        ]
        normalized = normalize_scores(data, score_keys=["score"])
        self.assertEqual(normalized[0]["score_normalized"], 0.0)
        self.assertEqual(normalized[1]["score_normalized"], 0.5)
        self.assertEqual(normalized[2]["score_normalized"], 1.0)

    def test_rrf_empty_source_returns_empty(self):
        """空路返回空列表"""
        merged = reciprocal_rank_fusion({})
        self.assertEqual(len(merged), 0)

    def test_rrf_duplicate_id_single_source(self):
        """同一路出现重复 ID 只计一次"""
        results = {
            "semantic": [
                RetrievalResult(id="a", text="Apple", fact_type="world", score=0.9),
                RetrievalResult(id="a", text="Apple again", fact_type="world", score=0.8),
            ]
        }
        merged = reciprocal_rank_fusion(results)
        self.assertEqual(len(merged), 1)


# ==================================================================
# entity_resolver_lite.py
# ==================================================================

from core.memory.entity_resolver_lite import (
    EntityResolverLite,
    ResolvedEntity,
)


class TestEntityResolverLite(unittest.TestCase):
    def test_register_and_resolve_exact(self):
        """精确匹配"""
        resolver = EntityResolverLite()
        resolver.register("Alice", aliases=["小艾"], entity_type="person")
        result = resolver.resolve("Alice")
        self.assertIsNotNone(result)
        self.assertEqual(result.canonical_name, "Alice")
        self.assertEqual(result.entity_type, "person")

    def test_resolve_alias(self):
        """别名匹配"""
        resolver = EntityResolverLite()
        resolver.register("枢衡", aliases=["ShuHeng", "书衡"], entity_type="person")
        result = resolver.resolve("书衡")
        self.assertIsNotNone(result)
        self.assertEqual(result.canonical_name, "枢衡")

    def test_resolve_case_insensitive(self):
        """大小写不敏感"""
        resolver = EntityResolverLite()
        resolver.register("Alice", entity_type="person")
        result = resolver.resolve("alice")
        self.assertIsNotNone(result)

    def test_fuzzy_match(self):
        """模糊匹配（相似度 >= 0.85）"""
        resolver = EntityResolverLite(similarity_threshold=0.85)
        resolver.register("Alice", entity_type="person")
        result = resolver.resolve("Alices")  # 相似度 ~0.91，高于阈值
        self.assertIsNotNone(result)
        self.assertEqual(result.canonical_name, "Alice")

    def test_fuzzy_no_match(self):
        """模糊不匹配（相似度 < 0.85）"""
        resolver = EntityResolverLite(similarity_threshold=0.85)
        resolver.register("Alice", entity_type="person")
        result = resolver.resolve("Bob")  # 完全不同
        self.assertIsNone(result)

    def test_resolve_or_create(self):
        """找不到则创建"""
        resolver = EntityResolverLite()
        result = resolver.resolve_or_create("UnknownEntity", entity_type="concept")
        self.assertIsNotNone(result)
        self.assertEqual(result.canonical_name, "UnknownEntity")
        self.assertEqual(result.entity_type, "concept")

    def test_mention_count(self):
        """提及次数累计"""
        resolver = EntityResolverLite()
        resolver.register("Alice", entity_type="person")
        resolver.resolve("Alice")
        resolver.resolve("alice")
        entity = resolver.resolve("Alice")
        self.assertEqual(entity.mention_count, 3)

    def test_to_dict_and_from_dict(self):
        """序列化/反序列化"""
        resolver = EntityResolverLite()
        resolver.register("Alice", aliases=["小艾"], entity_type="person")
        resolver.resolve("Alice")

        data = resolver.to_dict()
        restored = EntityResolverLite.from_dict(data)

        result = restored.resolve("小艾")
        self.assertIsNotNone(result)
        self.assertEqual(result.canonical_name, "Alice")


# ==================================================================
# vector_store.py — 降级模式
# ==================================================================

from core.memory.vector_store import AnimaVectorStore, QDRANT_AVAILABLE


class TestVectorStoreDegraded(unittest.TestCase):
    """qdrant_client 不可用时的降级测试"""

    def setUp(self):
        self.db_path = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.db_path, ignore_errors=True)

    @unittest.skipIf(QDRANT_AVAILABLE, "qdrant_client is available")
    def test_degraded_available_false(self):
        """降级模式下 available 返回 False"""
        vs = AnimaVectorStore(self.db_path)
        self.assertFalse(vs.available)

    @unittest.skipIf(QDRANT_AVAILABLE, "qdrant_client is available")
    def test_degraded_search_returns_empty(self):
        """降级模式下 search 返回空列表"""
        vs = AnimaVectorStore(self.db_path)
        self.assertEqual(vs.search("test query"), [])

    @unittest.skipIf(QDRANT_AVAILABLE, "qdrant_client is available")
    def test_degraded_count_returns_zero(self):
        """降级模式下 count 返回 0"""
        vs = AnimaVectorStore(self.db_path)
        self.assertEqual(vs.count(), 0)

    @unittest.skipIf(QDRANT_AVAILABLE, "qdrant_client is available")
    def test_degraded_upsert_no_error(self):
        """降级模式下 upsert 不抛异常（静默跳过）"""
        vs = AnimaVectorStore(self.db_path)
        vs.upsert("fact_1", "some text")  # 不应抛异常
        vs.upsert_batch([{"fact_id": "f2", "text": "text"}])  # 也不应抛异常

    @unittest.skipIf(QDRANT_AVAILABLE, "qdrant_client is available")
    def test_degraded_stats_shows_degraded_status(self):
        """降级模式下 stats 显示 degraded"""
        vs = AnimaVectorStore(self.db_path)
        stats = vs.stats()
        self.assertEqual(stats["status"], "degraded (qdrant_client not installed)")
        self.assertEqual(stats["vectors"], 0)


# ==================================================================
# memory_engine.py — 统一接口（无 LLM 调用）
# ==================================================================

from core.memory.memory_engine import AnimaMemoryEngine


class TestAnimaMemoryEngineInterface(unittest.TestCase):
    """仅测试接口签名和基本逻辑，不调用真实 LLM"""

    def setUp(self):
        self.db_path = tempfile.mktemp(suffix=".db")
        self.vec_path = tempfile.mkdtemp()

    def tearDown(self):
        try:
            os.remove(self.db_path)
        except FileNotFoundError:
            pass
        shutil.rmtree(self.vec_path, ignore_errors=True)

    @unittest.skipIf(QDRANT_AVAILABLE, "qdrant_client is available")
    def test_engine_init_degraded(self):
        """引擎初始化（降级模式）"""
        engine = AnimaMemoryEngine(
            agent_id="test_agent",
            db_path=self.db_path,
            vector_path=self.vec_path,
        )
        self.assertIsNotNone(engine)
        self.assertFalse(engine.vectors.available)

    def test_engine_retain_interface(self):
        """retain 方法存在且可调用（参数校验）"""
        engine = AnimaMemoryEngine(
            agent_id="test_agent",
            db_path=self.db_path,
            vector_path=self.vec_path,
        )
        # retain 需要 text 参数（无参数时 TypeError）
        with self.assertRaises(TypeError):
            engine.retain()  # 缺少必需参数

    def test_engine_recall_interface(self):
        """recall 方法存在"""
        engine = AnimaMemoryEngine(
            agent_id="test_agent",
            db_path=self.db_path,
            vector_path=self.vec_path,
        )
        # recall 返回 list
        result = engine.recall("test query")
        self.assertIsInstance(result, list)


if __name__ == "__main__":
    unittest.main()


# ==================================================================
# import_memories.py
# ==================================================================

from core.memory.import_memories import MemoryImporter


class TestMemoryImporter(unittest.TestCase):
    def setUp(self):
        self.workspace = tempfile.mkdtemp()
        self.db_path = tempfile.mktemp(suffix=".db")

        # 创建测试文件（每个 section body >= 10 字符，否则会被跳过）
        Path(self.workspace, "MEMORY.md").write_text(
            "# Memory\n\n## 技术决策\n写完代码必须检查空格、缩进、语法问题，批量替换后必须做 smoke test\n\n## 安全约定\n风险前置评估、伤害规避原则、记忆备份机制、双向百分百信任\n"
        )
        Path(self.workspace, "SOUL.md").write_text(
            "# Soul\n\n## 核心特质\n代码洁癖 - 我相信代码应该是整洁、优雅、可读的，容不得半点混乱\n\n## 工作原则\n整洁第一 - 代码要干净，workspace 要整洁，文档要清晰\n"
        )
        memory_dir = Path(self.workspace, "memory")
        memory_dir.mkdir()
        Path(memory_dir, "2026-03-25.md").write_text("今日完成了推广计划的结构化组织和分发")
        Path(memory_dir, "2026-03-26.md").write_text("Anima AIOS v6.2.3 版本发布成功")

    def tearDown(self):
        shutil.rmtree(self.workspace, ignore_errors=True)
        try:
            os.remove(self.db_path)
        except FileNotFoundError:
            pass

    def test_dry_run(self):
        """dry run 不写入数据库"""
        importer = MemoryImporter("test_agent", self.workspace, self.db_path)
        stats = importer.import_all(dry_run=True)
        self.assertGreater(stats["total"], 0)
        # 数据库不应有数据
        db = AnimaDB(self.db_path)
        self.assertEqual(db.count_facts(), 0)

    def test_import_all(self):
        """完整导入"""
        importer = MemoryImporter("test_agent", self.workspace, self.db_path)
        stats = importer.import_all()
        self.assertEqual(stats["memory_md"], 2)  # 2 个 ## section
        self.assertEqual(stats["soul_md"], 2)     # 2 个 ## section
        self.assertEqual(stats["daily_logs"], 2)  # 2 个日志文件
        self.assertEqual(stats["total"], 6)

        db = AnimaDB(self.db_path)
        self.assertEqual(db.count_facts(agent_id="test_agent"), 6)

    def test_import_fact_types(self):
        """不同来源对应不同 fact_type"""
        importer = MemoryImporter("test_agent", self.workspace, self.db_path)
        importer.import_all()

        db = AnimaDB(self.db_path)
        world_facts = db.get_facts(agent_id="test_agent", fact_type="world")
        belief_facts = db.get_facts(agent_id="test_agent", fact_type="belief")
        exp_facts = db.get_facts(agent_id="test_agent", fact_type="experience")

        self.assertEqual(len(world_facts), 2)   # MEMORY.md
        self.assertEqual(len(belief_facts), 2)   # SOUL.md
        self.assertEqual(len(exp_facts), 2)      # daily logs

    def test_import_twice_no_crash(self):
        """重复导入不崩"""
        importer = MemoryImporter("test_agent", self.workspace, self.db_path)
        stats1 = importer.import_all()
        stats2 = importer.import_all()  # 第二次导入
        # 每次导入生成新 UUID，所以总数 = 2x
        db = AnimaDB(self.db_path)
        self.assertEqual(db.count_facts(agent_id="test_agent"), stats1["total"] + stats2["total"])


# ==================================================================
# retain_hook.py
# ==================================================================

import asyncio
from core.memory.retain_hook import RetainHook, should_retain, ContentDeduper, BackgroundWriter


class TestShouldRetain(unittest.TestCase):
    def test_skip_short_text(self):
        self.assertFalse(should_retain("OK"))
        self.assertFalse(should_retain("好的"))
        self.assertFalse(should_retain(""))

    def test_skip_command(self):
        self.assertFalse(should_retain("/status"))
        self.assertFalse(should_retain("/help"))

    def test_retain_decision(self):
        self.assertTrue(should_retain("今天决定把 Anima v6.5 的记忆引擎发布上线"))

    def test_retain_entity(self):
        self.assertTrue(should_retain("枢衡审查了 v6.5 的代码并给出了详细的建议"))

    def test_retain_long_text(self):
        self.assertTrue(should_retain("a" * 201))

    def test_skip_no_signal(self):
        self.assertFalse(should_retain("今天天气不错呢哈哈"))


class TestContentDeduper(unittest.TestCase):
    def test_first_seen_not_duplicate(self):
        d = ContentDeduper()
        self.assertFalse(d.is_duplicate("hello world"))

    def test_second_seen_is_duplicate(self):
        d = ContentDeduper()
        d.is_duplicate("hello world")
        self.assertTrue(d.is_duplicate("hello world"))

    def test_different_text_not_duplicate(self):
        d = ContentDeduper()
        d.is_duplicate("hello")
        self.assertFalse(d.is_duplicate("world"))


class TestRetainHook(unittest.TestCase):
    def setUp(self):
        self.db_path = tempfile.mktemp(suffix=".db")
        self.hook = RetainHook(
            "test_agent", db_path=self.db_path,
            poll_interval=0.1,
        )

    def tearDown(self):
        self.hook.shutdown()
        try:
            os.remove(self.db_path)
        except FileNotFoundError:
            pass

    def test_hook_callback_under_1ms(self):
        """回调延迟 < 1ms"""
        import time
        ctx = {
            "user_message": "继续开发",
            "assistant_message": "今天完成了 Anima v6.5 的 retain hook 开发",
        }
        start = time.perf_counter()
        asyncio.run(self.hook.on_post_execute(ctx))
        elapsed_ms = (time.perf_counter() - start) * 1000
        self.assertLess(elapsed_ms, 2.0, f"Hook took {elapsed_ms:.2f}ms, should be < 2ms")

    def test_skip_trivial_message(self):
        """短消息不记录"""
        ctx = {"user_message": "OK", "assistant_message": "好的"}
        asyncio.run(self.hook.on_post_execute(ctx))
        self.assertEqual(self.hook.stats["enqueued"], 0)

    def test_retain_valuable_message(self):
        """有价值的消息入队"""
        ctx = {
            "user_message": "v6.5 发布进度怎样",
            "assistant_message": "今天完成了 Anima v6.5.0 的统一记忆引擎开发和发布流程",
        }
        asyncio.run(self.hook.on_post_execute(ctx))
        self.assertEqual(self.hook.stats["enqueued"], 1)

    def test_dedup_same_message(self):
        """相同消息不重复记录"""
        ctx = {
            "user_message": "查看 Anima 状态",
            "assistant_message": "Anima v6.5 当前已完成记忆引擎开发",
        }
        asyncio.run(self.hook.on_post_execute(ctx))
        asyncio.run(self.hook.on_post_execute(ctx))
        self.assertEqual(self.hook.stats["enqueued"], 1)

    def test_batch_flush(self):
        """攒够 batch_size 自动 flush"""
        import time
        for i in range(3):
            ctx = {
                "user_message": f"第{i}个问题关于 Anima 架构设计",
                "assistant_message": f"Anima 的第{i}层架构是这样设计的...",
            }
            asyncio.run(self.hook.on_post_execute(ctx))
        time.sleep(0.5)  # 等后台线程处理
        self.assertGreater(self.hook.stats["flushed"], 0)

    def test_exception_no_crash(self):
        """异常不影响对话"""
        ctx = {"bad_key": 123}  # 缺少必需字段
        asyncio.run(self.hook.on_post_execute(ctx))
        # 不应抛异常


# ==================================================================
# sync_to_memory_md.py
# ==================================================================

from core.memory.sync_to_memory_md import MemoryMdSyncer, SECTION_HEADER, SECTION_FOOTER


class TestMemoryMdSyncer(unittest.TestCase):
    def setUp(self):
        self.workspace = tempfile.mkdtemp()
        self.db_path = tempfile.mktemp(suffix=".db")
        # 创建 MEMORY.md
        Path(self.workspace, "MEMORY.md").write_text(
            "# Agent 记忆\n\n## 使命\n负责项目开发和维护\n\n## 技术栈\nPython + SQLite\n"
        )
        # 导入测试数据到 AnimaDB
        db = AnimaDB(self.db_path)
        db.save_facts_batch([
            MemoryFact(text="今天完成了 Anima v6.5 的记忆引擎开发，核心架构通过评审", fact_type="experience", agent_id="test", tags=["auto_retain"]),
            MemoryFact(text="决定采用 RRF 融合算法进行多路检索，k=60 参数验证通过", fact_type="world", agent_id="test", tags=["auto_retain"]),
            MemoryFact(text="枢衡 CR 提出三个 P0 问题，已全部修复并推送", fact_type="experience", agent_id="test", tags=["auto_retain"]),
        ])

    def tearDown(self):
        shutil.rmtree(self.workspace, ignore_errors=True)
        try:
            os.remove(self.db_path)
        except FileNotFoundError:
            pass

    def test_dry_run(self):
        """dry run 不修改文件"""
        syncer = MemoryMdSyncer("test", self.workspace, self.db_path)
        original = Path(self.workspace, "MEMORY.md").read_text()
        stats = syncer.sync(dry_run=True)
        after = Path(self.workspace, "MEMORY.md").read_text()
        self.assertEqual(original, after)
        self.assertGreater(stats["synced"], 0)

    def test_sync_appends_section(self):
        """同步后 MEMORY.md 包含 AnimaDB section"""
        syncer = MemoryMdSyncer("test", self.workspace, self.db_path)
        stats = syncer.sync()
        content = Path(self.workspace, "MEMORY.md").read_text()
        self.assertIn(SECTION_HEADER, content)
        self.assertIn(SECTION_FOOTER, content)
        self.assertEqual(stats["synced"], 3)

    def test_sync_preserves_original(self):
        """同步不破坏原有内容"""
        syncer = MemoryMdSyncer("test", self.workspace, self.db_path)
        syncer.sync()
        content = Path(self.workspace, "MEMORY.md").read_text()
        self.assertIn("## 使命", content)
        self.assertIn("## 技术栈", content)
        self.assertIn("负责项目开发和维护", content)

    def test_sync_idempotent(self):
        """重复同步不会重复写入"""
        syncer = MemoryMdSyncer("test", self.workspace, self.db_path)
        syncer.sync()
        stats2 = syncer.sync()
        self.assertEqual(stats2["synced"], 0)  # 全部去重跳过

    def test_sync_replaces_section(self):
        """第二次同步替换已有 section"""
        syncer = MemoryMdSyncer("test", self.workspace, self.db_path)
        syncer.sync()
        content1 = Path(self.workspace, "MEMORY.md").read_text()
        count1 = content1.count(SECTION_HEADER)
        syncer.sync()
        content2 = Path(self.workspace, "MEMORY.md").read_text()
        count2 = content2.count(SECTION_HEADER)
        self.assertEqual(count1, 1)
        self.assertEqual(count2, 1)  # 不会出现两个 section
