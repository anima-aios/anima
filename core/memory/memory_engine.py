"""
Anima v6.5 统一记忆引擎

整合所有核心算法：
- 事实提取（Gemma 4 + fact_extraction_prompts）
- 图关系存储（LinkExpansionLite + AnimaDB）
- Observation 合并（observation_merge_prompts）
- 多路检索（RRF 融合）
- 实体消解（EntityResolverLite）

用法：
    engine = AnimaMemoryEngine(agent_id="清禾")
    engine.retain("Alice works at Google and likes Python")
    results = engine.recall("What does Alice do?")
"""

import json
import logging
import uuid
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

try:
    from .storage import AnimaDB, MemoryFact, Observation
    from .rrf_fusion import reciprocal_rank_fusion, RetrievalResult
    from .fact_extraction_prompts import (
        FACT_EXTRACTION_SYSTEM_PROMPT,
        FACT_EXTRACTION_USER_TEMPLATE,
        ExtractedFact, Entity, CausalRelation,
        infer_temporal_date,
    )
    from .observation_merge_prompts import (
        build_consolidation_prompt,
        ConsolidationResult,
        CreateAction, UpdateAction, DeleteAction,
    )
    from .entity_resolver_lite import EntityResolverLite
    from .link_expansion_lite import LinkExpansionLite, MemoryUnit
    from .vector_store import AnimaVectorStore
except ImportError:
    from storage import AnimaDB, MemoryFact, Observation
    from rrf_fusion import reciprocal_rank_fusion, RetrievalResult
    from fact_extraction_prompts import (
        FACT_EXTRACTION_SYSTEM_PROMPT,
        FACT_EXTRACTION_USER_TEMPLATE,
        ExtractedFact, Entity, CausalRelation,
        infer_temporal_date,
    )
    from observation_merge_prompts import (
        build_consolidation_prompt,
        ConsolidationResult,
        CreateAction, UpdateAction, DeleteAction,
    )
    from entity_resolver_lite import EntityResolverLite
    from link_expansion_lite import LinkExpansionLite, MemoryUnit
    from vector_store import AnimaVectorStore

logger = logging.getLogger(__name__)


# ============================================================
# LLM 接口（抽象层，兼容任意 LLM）
# ============================================================

class LLMInterface:
    """LLM 接口抽象层
    
    优先级：
    1. OpenClaw agent 命令（openclaw agent "..."）— 跟随用户配置的模型
    2. Ollama API（http://localhost:11434）— 本地模型
    3. 降级：返回空字符串，跳过 LLM 提取
    """

    def __init__(self, model: str = "gemma4:26b"):
        self.model = model
        self._backend = self._detect_backend()
        logger.info(f"LLMInterface backend: {self._backend}")

    def _detect_backend(self) -> str:
        """检测可用的 LLM 后端"""
        # 1. 检查 OpenClaw
        import shutil
        if shutil.which("openclaw"):
            try:
                import subprocess
                result = subprocess.run(
                    ["openclaw", "agent", "echo test"],
                    capture_output=True, text=True, timeout=10,
                )
                if result.returncode == 0:
                    return "openclaw"
            except Exception:
                pass

        # 2. 检查 Ollama
        try:
            import urllib.request
            req = urllib.request.Request("http://localhost:11434/api/tags")
            with urllib.request.urlopen(req, timeout=5):
                return "ollama"
        except Exception:
            pass

        logger.warning("No LLM backend available. Retain/Reflect will be disabled.")
        return "none"

    def generate(self, system: str, user: str) -> str:
        """
        调用 LLM 生成文本。

        根据检测到的后端自动选择：
        - openclaw: 通过 openclaw agent 命令调用
        - ollama: 通过 Ollama HTTP API 调用
        - none: 返回空字符串
        """
        if self._backend == "openclaw":
            return self._generate_openclaw(system, user)
        elif self._backend == "ollama":
            return self._generate_ollama(system, user)
        else:
            logger.warning("No LLM backend. Skipping generation.")
            return ""

    def _generate_openclaw(self, system: str, user: str) -> str:
        """通过 OpenClaw agent 命令调用 LLM"""
        import subprocess
        prompt = f"[System]\n{system}\n\n[User]\n{user}"
        result = subprocess.run(
            ["openclaw", "agent", prompt],
            capture_output=True, text=True, timeout=180,
        )
        if result.returncode != 0:
            raise RuntimeError(f"openclaw agent failed: {result.stderr[:200]}")
        return result.stdout.strip()

    def _generate_ollama(self, system: str, user: str) -> str:
        """通过 Ollama API 调用 LLM"""
        import urllib.request
        payload = {
            "model": self.model,
            "system": system,
            "prompt": user,
            "stream": False,
            "options": {"temperature": 0.1},
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            "http://localhost:11434/api/generate",
            data=data,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=180) as resp:
            result = json.loads(resp.read().decode("utf-8"))
        return result["response"].strip()


# ============================================================
# 统一记忆引擎
# ============================================================

@dataclass
class RecallResult:
    """检索结果"""
    id: str
    text: str
    fact_type: str
    score: float
    sources: dict[str, int]  # 来源 → 排名
    metadata: dict[str, Any]


class AnimaMemoryEngine:
    """
    Anima 统一记忆引擎。

    整合：事实提取 → 图关系构建 → Observation 合并 → 多路检索
    """

    def __init__(
        self,
        agent_id: str,
        db_path: str = "~/.anima/anima.db",
        vector_path: str = "~/.anima/vectors",
        graph_path: str = "~/.anima/memory_graph.json",
        entity_path: str = "~/.anima/entity_resolver.json",
        llm_model: str = "gemma4:26b",
        embed_model: str = "nomic-embed-text",
    ):
        self.agent_id = agent_id
        self.db = AnimaDB(db_path)
        self.llm = LLMInterface(model=llm_model)

        # 向量存储（Qdrant 本地文件模式）
        self.vectors = AnimaVectorStore(
            storage_path=vector_path,
            embed_model=embed_model,
        )

        # 图关系引擎
        self.graph = LinkExpansionLite(graph_path)

        # 实体消解器
        self.entity_resolver = EntityResolverLite()
        if Path(entity_path).exists():
            data = json.loads(Path(entity_path).read_text())
            self.entity_resolver = EntityResolverLite.from_dict(data)

        # 预注册团队成员
        self._register_team_entities()

        logger.info(f"AnimaMemoryEngine initialized for {agent_id}")

    def _register_team_entities(self):
        """预注册团队成员实体"""
        team = [
            ("清禾", ["小禾", "Qinghe", "清禾_Anima"], "agent"),
            ("枢衡", ["Shuheng", "枢衡_Anima"], "agent"),
            ("立文", ["周立文", "liruoZhou", "立文_Anima"], "agent"),
            ("日安", ["Rian", "日安_Anima"], "agent"),
        ]
        for name, aliases, etype in team:
            self.entity_resolver.register(name, aliases=aliases, entity_type=etype)

    # ============================================================
    # Retain：记忆写入
    # ============================================================

    def retain(self, text: str, source: str = "conversation") -> list[str]:
        """
        将文本内容转化为结构化记忆并存储。

        流程：
        1. LLM 提取事实 + 实体
        2. 实体消解
        3. 写入 AnimaDB（SQLite）
        4. 构建图关系（Entity / Semantic / Causal links）
        5. 后台 Observation 合并

        Args:
            text: 原始文本（对话/笔记/文档）
            source: 来源标识

        Returns:
            写入的记忆 ID 列表
        """
        # Step 1: LLM 提取事实
        facts = self._extract_facts(text)
        if not facts:
            logger.debug(f"No facts extracted from: {text[:50]}...")
            return []

        # Step 2: 实体消解
        memory_ids = []
        for fact in facts:
            fact_id = str(uuid.uuid4())

            # 消解实体（fact.entities 是 Entity 对象列表）
            resolved_entities = []
            for entity in (fact.entities or []):
                entity_name = entity.name if hasattr(entity, 'name') else str(entity)
                if not entity_name:
                    continue
                resolved = self.entity_resolver.resolve_or_create(entity_name)
                resolved_entities.append(resolved.canonical_name)

            # 写入 SQLite + Qdrant
            memory_fact = MemoryFact(
                id=fact_id,
                text=fact.fact,
                fact_type=fact.fact_type,
                agent_id=self.agent_id,
                entities=resolved_entities,
                occurred_start=fact.occurred_start or infer_temporal_date(fact.fact),
                occurred_end=fact.occurred_end,
                where=fact.where,
                tags=[],
                source=source,
            )
            self.db.save_fact(memory_fact)

            # 写入向量索引
            try:
                self.vectors.upsert(fact_id, fact.fact, {
                    "agent_id": self.agent_id,
                    "fact_type": fact.fact_type,
                    "entities": json.dumps(resolved_entities),
                })
            except Exception as e:
                logger.warning(f"Vector upsert failed: {e}")

            # 构建图关系
            self._build_graph_links(fact_id, resolved_entities, fact)

            memory_ids.append(fact_id)

        # Step 3: 后台 Observation 合并（异步，这里同步执行）
        self._consolidate_observations(memory_ids)

        # 保存实体消解器状态
        self._save_entity_resolver()

        logger.info(f"Retained {len(memory_ids)} facts for {self.agent_id}")
        return memory_ids

    def _extract_facts(self, text: str) -> list[ExtractedFact]:
        """调用 LLM 提取事实"""
        system = FACT_EXTRACTION_SYSTEM_PROMPT
        user = FACT_EXTRACTION_USER_TEMPLATE.format(
            content=text,
            current_date=datetime.now().strftime("%Y-%m-%d"),
            speaker=self.agent_id,
        )

        try:
            response = self.llm.generate(system, user)
            # 解析 JSON 输出
            # 去除 markdown 代码块包裹
            raw_output = response.strip()
            if raw_output.startswith('```'):
                # 去掉 ```json ... ``` 包裹
                lines = raw_output.split('\n')
                if lines[0].strip().startswith('```'):
                    lines = lines[1:]
                if lines and lines[-1].strip().startswith('```'):
                    lines = lines[:-1]
                raw_output = "\n".join(lines).strip()

            try:
                facts_data = json.loads(raw_output)
            except json.JSONDecodeError:
                import re
                # 尝试提取 JSON 数组或对象
                match = re.search(r'(\[[\s\S]*\]|\{[\s\S]*\})', raw_output)
                if match:
                    try:
                        facts_data = json.loads(match.group(1))
                    except json.JSONDecodeError:
                        logger.warning(f"Failed to parse LLM output as JSON: {raw_output[:200]}...")
                        return []
                else:
                    logger.warning(f"No JSON found in LLM output: {raw_output[:200]}...")
                    return []

            if isinstance(facts_data, dict) and "facts" in facts_data:
                facts_data = facts_data["facts"]
            if not isinstance(facts_data, list):
                return []

            facts = []
            for item in facts_data:
                # entities 可能是字符串数组（LLM 直接返回名字）也可能是对象数组
                entities = []
                for e in item.get("entities", []):
                    if isinstance(e, str):
                        entities.append(Entity(name=e, entity_type="person"))
                    elif isinstance(e, dict):
                        entities.append(Entity(
                            name=e.get("name", e.get("entity_name", "")),
                            entity_type=e.get("entity_type", "person"),
                        ))

                causal = [CausalRelation(
                    target_fact_index=c["target_fact_index"],
                    relation_type=c.get("relation_type", "caused_by"),
                    strength=c.get("strength", 1.0),
                ) for c in item.get("causal_relations", [])]

                facts.append(ExtractedFact(
                    fact=item["fact"],
                    fact_type=item.get("fact_type", "world"),
                    occurred_start=item.get("occurred_start"),
                    occurred_end=item.get("occurred_end"),
                    where=item.get("where"),
                    entities=entities,
                    causal_relations=causal,
                ))
            logger.info(f"Extracted {len(facts)} facts from input text")
            return facts
        except Exception as e:
            logger.warning(f"Failed to extract facts: {e}")
            return []

    def _build_graph_links(self, fact_id: str, entities: list[str], fact: ExtractedFact):
        """构建图关系"""
        # Entity Links
        self.graph.add_entity_links(fact_id, entities)

        # Causal Links
        if fact.causal_relations:
            # 找关联事实（通过 target_fact_index，这里简化处理）
            for causal in fact.causal_relations:
                # causal.target_fact_index 指向同批次其他事实，简化处理
                pass

        self.graph.save()

    def _consolidate_observations(self, new_fact_ids: list[str]):
        """合并新事实到 Observation"""
        if not new_fact_ids:
            return

        # 读取新事实
        new_facts = []
        all_facts = self.db.get_facts(agent_id=self.agent_id, limit=10000)
        id_to_fact = {f.id: f for f in all_facts}
        for fid in new_fact_ids:
            if fid in id_to_fact:
                f = id_to_fact[fid]
                new_facts.append({"id": f.id, "text": f.text, "entities": f.entities})

        # 读取现有 Observations
        existing_obs = self.db.get_observations(agent_id=self.agent_id, limit=100)
        obs_list = [{"id": o.id, "text": o.text, "proof_count": o.proof_count} for o in existing_obs]

        if not new_facts:
            return

        # 构建 LLM Prompt
        prompt = build_consolidation_prompt(new_facts, obs_list)

        # 调用 LLM
        try:
            response = self.llm.generate(
                "You are a memory consolidation system. Output ONLY JSON.",
                prompt + "\n\nOutput the JSON now.",
            )
            # 提取 JSON
            import re
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                result = json.loads(json_match.group())

                creates: list[CreateAction] = []
                updates: list[UpdateAction] = []
                deletes: list[DeleteAction] = []

                for c in result.get("creates", []):
                    creates.append(CreateAction(text=c["text"], source_fact_ids=c["source_fact_ids"]))
                for u in result.get("updates", []):
                    updates.append(UpdateAction(
                        text=u["text"],
                        observation_id=u["observation_id"],
                        source_fact_ids=u["source_fact_ids"],
                    ))
                for d in result.get("deletes", []):
                    deletes.append(DeleteAction(observation_id=d["observation_id"]))

                # 执行合并操作
                self._apply_consolidation(creates, updates, deletes)

        except Exception as e:
            logger.warning(f"Consolidation failed: {e}")

    def _apply_consolidation(
        self,
        creates: list[CreateAction],
        updates: list[UpdateAction],
        deletes: list[DeleteAction],
    ):
        """执行合并操作"""
        for c in creates:
            obs = Observation(
                text=c.text,
                agent_id=self.agent_id,
                proof_count=len(c.source_fact_ids),
                source_fact_ids=c.source_fact_ids,
            )
            self.db.save_observation(obs)

        for u in updates:
            self.db.update_observation(u.observation_id, u.text, u.source_fact_ids)

        for d in deletes:
            self.db.delete_observation(d.observation_id)

    def _save_entity_resolver(self):
        """保存实体消解器状态"""
        path = Path("~/.anima/entity_resolver.json").expanduser()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.entity_resolver.to_dict(), ensure_ascii=False, indent=2))

    # ============================================================
    # Recall：记忆检索
    # ============================================================

    def recall(
        self,
        query: str,
        limit: int = 20,
        fact_types: list[str] | None = None,
    ) -> list[RecallResult]:
        """
        多路检索记忆。

        流程：
        1. 语义检索（Ollama embedding）
        2. 关键词检索（SQLite LIKE）
        3. 图遍历（LinkExpansion 三信号）
        4. 时间检索（SQLite 时间过滤）
        5. RRF 融合排序

        Args:
            query: 自然语言查询
            limit: 返回结果数量
            fact_types: 过滤 fact_type（world/experience/observation）

        Returns:
            按 RRF 分数排序的检索结果
        """
        ft_filter = fact_types or ["world", "experience", "observation"]
        results_by_method: dict[str, list[RetrievalResult]] = {
            "semantic": [],
            "keyword": [],
            "graph": [],
            "temporal": [],
        }

        # Step 1: 语义检索（Qdrant）
        try:
            qdrant_results = self.vectors.search(
                query, limit=limit * 2, agent_id=self.agent_id,
            )
            results_by_method["semantic"] = [
                RetrievalResult(
                    id=r["fact_id"], text=r["text"],
                    fact_type=r.get("fact_type", "world"),
                    score=r["score"],
                    metadata={"created_at": r.get("created_at", "")},
                )
                for r in qdrant_results
            ]
        except Exception as e:
            logger.warning(f"Semantic search failed: {e}")

        # Step 2: 关键词检索（SQLite LIKE）
        keyword_results = self._keyword_search(query, limit=limit * 2, fact_types=ft_filter)
        results_by_method["keyword"] = keyword_results

        # Step 3: 图遍历（以语义结果 top-3 为种子）
        if results_by_method["semantic"]:
            seed_ids = [r.id for r in results_by_method["semantic"][:3]]
            all_results = results_by_method["semantic"] + results_by_method["keyword"]
            all_units = {r.id: MemoryUnit(id=r.id, text=r.text, fact_type=r.fact_type)
                        for r in all_results}
            expanded = self.graph.expand(
                seed_ids=seed_ids,
                memory_units=all_units,
                budget=limit * 2,
            )
            id_to_result = {r.id: r for r in all_results}
            graph_results = [
                RetrievalResult(
                    id=mid, text=id_to_result[mid].text if mid in id_to_result else "",
                    fact_type=id_to_result[mid].fact_type if mid in id_to_result else "world",
                    score=score,
                )
                for mid, score in expanded
            ]
            results_by_method["graph"] = graph_results

        # Step 4: 时间检索（从关键词结果中过滤近期记忆）
        recent_cutoff = (datetime.now().timestamp() - 7 * 86400)
        recent_results = [
            r for r in results_by_method["keyword"]
            if datetime.fromisoformat(r.metadata.get("created_at", "1970-01-01")).timestamp() > recent_cutoff
        ]
        results_by_method["temporal"] = recent_results

        # Step 5: RRF 融合
        non_empty = {k: v for k, v in results_by_method.items() if v}
        if not non_empty:
            return []

        merged = reciprocal_rank_fusion(non_empty, k=60)

        return [
            RecallResult(
                id=m.result.id,
                text=m.result.text,
                fact_type=m.result.fact_type,
                score=m.rrf_score,
                sources=m.source_ranks,
                metadata={},
            )
            for m in merged[:limit]
        ]

    # 语义检索已通过 self.vectors (Qdrant) 实现

    def _keyword_search(
        self,
        query: str,
        limit: int,
        fact_types: list[str],
    ) -> list[RetrievalResult]:
        """SQLite LIKE 关键词检索"""
        all_facts = self.db.get_facts(agent_id=self.agent_id, limit=500)
        keywords = query.lower().split()

        scored = []
        for fact in all_facts:
            if fact.fact_type not in fact_types:
                continue
            text_lower = fact.text.lower()
            matches = sum(1 for kw in keywords if kw in text_lower)
            if matches > 0:
                # BM25 风格评分
                score = matches / len(keywords) * 10.0
                scored.append((score, fact))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [
            RetrievalResult(
                id=f.id,
                text=f.text,
                fact_type=f.fact_type,
                score=score,
                metadata={"created_at": f.created_at},
            )
            for score, f in scored[:limit]
        ]

    # ============================================================
    # Reflect：自主推理（Agentic Loop）
    # ============================================================

    def reflect(self, question: str, max_iterations: int = 5) -> str:
        """
        自主推理循环。

        通过多轮调用 Recall + LLM 推理来回答复杂问题。
        """
        context = []
        iterations = 0

        while iterations < max_iterations:
            iterations += 1

            # 检索相关记忆
            results = self.recall(question, limit=10)
            if not results:
                break

            # 追加到上下文
            memory_text = "\n".join(f"- {r.text}" for r in results)
            context.append(f"[Iteration {iterations}] Related memories:\n{memory_text}")

            # 检查是否需要更多上下文
            if iterations == 1 and len(results) >= 3:
                # 如果 top-3 结果已经很相关，可能不需要继续
                top_score = results[0].score
                if top_score > 0.9:
                    break

        # 最终推理
        system = (
            "You are Anima's memory reflection system. "
            "Based on the retrieved memories, answer the question. "
            "If the memories don't contain enough information, say so honestly."
        )
        user = f"Question: {question}\n\nRetrieved memories:\n" + "\n\n".join(context)

        try:
            return self.llm.generate(system, user)
        except Exception as e:
            logger.error(f"Reflect failed: {e}")
            return f"Reflection failed: {e}"

    # ============================================================
    # 统计
    # ============================================================

    def stats(self) -> dict:
        """返回引擎统计"""
        return {
            "db": self.db.stats(),
            "vectors": self.vectors.stats(),
            "graph": self.graph.stats(),
            "entities": len(self.entity_resolver.get_all_entities()),
        }
