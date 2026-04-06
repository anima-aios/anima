"""
图遍历三信号 - 从 Hindsight 提取并适配 Anima

原始来源：vectorize-io/hindsight search/link_expansion_retrieval.py (MIT License)
适配：清禾 @ 2026-04-06
改动：移除 PostgreSQL/asyncpg 依赖，使用 JSON 邻接表存储

Hindsight 的图遍历通过三种并行信号扩展记忆：
1. Entity Links — 共同出现的实体数量（实时计算）
2. Semantic Links — 预计算 kNN 图（top-5, similarity≥0.7）
3. Causal Links — 因果关系链（caused_by/enables/prevents）

得分合并方式：
- Entity score: tanh(count × 0.5) → [0, 1]
- Semantic score: similarity weight → [0.7, 1.0]
- Causal score: weight + 1.0（最高质量信号，加强）
- 同一记忆在多个信号中出现 → 累加分数 → 奖励收敛证据
"""

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class MemoryLink:
    """记忆间的链接"""
    source_id: str
    target_id: str
    link_type: str    # entity / semantic / causal
    weight: float = 1.0
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class MemoryUnit:
    """记忆单元"""
    id: str
    text: str
    fact_type: str       # world / experience / observation
    entities: list[str] = field(default_factory=list)  # 包含的实体名称
    embedding: list[float] | None = None  # 向量嵌入（可选）
    metadata: dict[str, Any] = field(default_factory=dict)


class LinkExpansionLite:
    """
    轻量图遍历检索器。

    使用 JSON 邻接表替代 PostgreSQL memory_links 表。
    适合 Anima 场景（记忆数量 < 10万条）。
    """

    def __init__(self, storage_path: str | Path | None = None):
        """
        Args:
            storage_path: JSON 邻接表存储路径（默认内存模式）
        """
        self.links: list[MemoryLink] = []
        self.storage_path = Path(storage_path) if storage_path else None

        # 索引：source_id → [link, ...]
        self._source_index: dict[str, list[MemoryLink]] = {}
        # 索引：target_id → [link, ...]
        self._target_index: dict[str, list[MemoryLink]] = {}
        # 索引：entity_name → [memory_id, ...]
        self._entity_index: dict[str, set[str]] = {}

        if self.storage_path and self.storage_path.exists():
            self._load()

    # ============================================================
    # 写入（Retain 时调用）
    # ============================================================

    def add_entity_links(self, memory_id: str, entities: list[str]):
        """
        注册实体关系。

        在 Retain 时调用，将记忆单元的实体加入索引。
        Entity links 在查询时实时计算共现数量（不预存链接）。
        """
        for entity in entities:
            if entity not in self._entity_index:
                self._entity_index[entity] = set()
            self._entity_index[entity].add(memory_id)

    def add_semantic_link(self, source_id: str, target_id: str, similarity: float):
        """
        添加语义链接（预计算 kNN 图）。

        在 Retain 时调用，将新记忆与最相似的 top-5 记忆建立链接。
        阈值：similarity >= 0.7
        """
        if similarity < 0.7:
            return

        link = MemoryLink(
            source_id=source_id,
            target_id=target_id,
            link_type="semantic",
            weight=similarity,
        )
        self._add_link(link)

    def add_causal_link(
        self,
        source_id: str,
        target_id: str,
        relation_type: str = "caused_by",
        strength: float = 1.0,
    ):
        """添加因果链接"""
        link = MemoryLink(
            source_id=source_id,
            target_id=target_id,
            link_type="causal",
            weight=strength,
            metadata={"relation_type": relation_type},
        )
        self._add_link(link)

    # ============================================================
    # 查询（Recall 时调用）
    # ============================================================

    def expand(
        self,
        seed_ids: list[str],
        memory_units: dict[str, MemoryUnit],
        budget: int = 50,
    ) -> list[tuple[str, float]]:
        """
        从种子记忆出发，通过三信号扩展找到相关记忆。

        Args:
            seed_ids: 种子记忆 ID 列表（来自语义/时间检索的 top 结果）
            memory_units: 所有记忆单元的索引 {id: MemoryUnit}
            budget: 最大返回数量

        Returns:
            [(memory_id, score), ...] 按分数降序排列
        """
        seed_set = set(seed_ids)

        # 三路并行扩展
        entity_scores = self._expand_entity(seed_ids, seed_set, memory_units)
        semantic_scores = self._expand_semantic(seed_ids, seed_set)
        causal_scores = self._expand_causal(seed_ids, seed_set)

        # 合并三路分数（累加）
        combined: dict[str, float] = {}
        for scores in [entity_scores, semantic_scores, causal_scores]:
            for mid, score in scores.items():
                if mid not in seed_set:  # 排除种子自身
                    combined[mid] = combined.get(mid, 0.0) + score

        # 按分数降序，取 top budget
        sorted_results = sorted(combined.items(), key=lambda x: x[1], reverse=True)
        return sorted_results[:budget]

    def _expand_entity(
        self,
        seed_ids: list[str],
        seed_set: set[str],
        memory_units: dict[str, MemoryUnit],
    ) -> dict[str, float]:
        """
        Entity Links 扩展。

        计算每个候选记忆与种子集合共享的实体数量。
        得分：tanh(shared_count × 0.5)
        """
        # 收集种子的所有实体
        seed_entities: set[str] = set()
        for sid in seed_ids:
            if sid in memory_units:
                seed_entities.update(memory_units[sid].entities)

        if not seed_entities:
            return {}

        # 找到包含这些实体的其他记忆
        candidate_entity_count: dict[str, int] = {}
        for entity in seed_entities:
            for mid in self._entity_index.get(entity, set()):
                if mid not in seed_set:
                    candidate_entity_count[mid] = candidate_entity_count.get(mid, 0) + 1

        # tanh(count × 0.5) 映射到 [0, 1]
        return {
            mid: math.tanh(count * 0.5)
            for mid, count in candidate_entity_count.items()
        }

    def _expand_semantic(
        self,
        seed_ids: list[str],
        seed_set: set[str],
    ) -> dict[str, float]:
        """
        Semantic Links 扩展。

        通过预计算的 kNN 图找到语义相关的记忆。
        双向查找（图不对称）。
        """
        scores: dict[str, float] = {}

        for sid in seed_ids:
            # 正向：source → target
            for link in self._source_index.get(sid, []):
                if link.link_type == "semantic" and link.target_id not in seed_set:
                    mid = link.target_id
                    scores[mid] = max(scores.get(mid, 0.0), link.weight)

            # 反向：target → source
            for link in self._target_index.get(sid, []):
                if link.link_type == "semantic" and link.source_id not in seed_set:
                    mid = link.source_id
                    scores[mid] = max(scores.get(mid, 0.0), link.weight)

        return scores

    def _expand_causal(
        self,
        seed_ids: list[str],
        seed_set: set[str],
    ) -> dict[str, float]:
        """
        Causal Links 扩展。

        因果链是最高质量信号，得分 = weight + 1.0（加强）。
        双向查找。
        """
        scores: dict[str, float] = {}

        for sid in seed_ids:
            for link in self._source_index.get(sid, []):
                if link.link_type == "causal" and link.target_id not in seed_set:
                    mid = link.target_id
                    scores[mid] = max(scores.get(mid, 0.0), link.weight + 1.0)

            for link in self._target_index.get(sid, []):
                if link.link_type == "causal" and link.source_id not in seed_set:
                    mid = link.source_id
                    scores[mid] = max(scores.get(mid, 0.0), link.weight + 1.0)

        return scores

    # ============================================================
    # 内部方法
    # ============================================================

    def _add_link(self, link: MemoryLink):
        self.links.append(link)
        self._source_index.setdefault(link.source_id, []).append(link)
        self._target_index.setdefault(link.target_id, []).append(link)

    def _load(self):
        """从 JSON 文件加载"""
        data = json.loads(self.storage_path.read_text())
        for item in data.get("links", []):
            link = MemoryLink(**item)
            self._add_link(link)
        for entity, mids in data.get("entity_index", {}).items():
            self._entity_index[entity] = set(mids)

    def save(self):
        """保存到 JSON 文件"""
        if not self.storage_path:
            return
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "links": [
                {
                    "source_id": l.source_id,
                    "target_id": l.target_id,
                    "link_type": l.link_type,
                    "weight": l.weight,
                    "metadata": l.metadata,
                }
                for l in self.links
            ],
            "entity_index": {
                entity: list(mids) for entity, mids in self._entity_index.items()
            },
        }
        self.storage_path.write_text(json.dumps(data, ensure_ascii=False, indent=2))

    def stats(self) -> dict:
        """返回统计信息"""
        type_counts = {}
        for link in self.links:
            type_counts[link.link_type] = type_counts.get(link.link_type, 0) + 1
        return {
            "total_links": len(self.links),
            "entity_count": len(self._entity_index),
            "link_types": type_counts,
        }
