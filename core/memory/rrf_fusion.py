"""
RRF 多路融合算法 - 从 Hindsight 提取并适配 Anima

原始来源：vectorize-io/hindsight search/fusion.py (MIT License)
适配：清禾 @ 2026-04-06
改动：移除 PostgreSQL 依赖，使用纯 Python 数据结构

RRF 公式：score(d) = Σ 1 / (k + rank(d))
k=60 是业界标准值，平衡排名差异和分数差异的影响。
在越多检索策略中出现的结果排名越高。
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class RetrievalResult:
    """单条检索结果"""
    id: str           # 记忆单元 ID
    text: str         # 记忆文本
    fact_type: str    # world / experience / observation
    score: float = 0.0  # 检索得分（语义相似度 / BM25 / 图激活值）
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class MergedCandidate:
    """RRF 融合后的候选结果"""
    result: RetrievalResult
    rrf_score: float
    rrf_rank: int = 0
    source_ranks: dict[str, int] = field(default_factory=dict)  # 来源 → 排名

    @property
    def id(self) -> str:
        return self.result.id


def reciprocal_rank_fusion(
    result_lists: dict[str, list[RetrievalResult]],
    k: int = 60,
) -> list[MergedCandidate]:
    """
    多路检索结果 RRF 融合。

    Args:
        result_lists: {"semantic": [...], "keyword": [...], "graph": [...], "temporal": [...]}
        k: RRF 常数（默认 60）

    Returns:
        按 RRF 分数排序的融合结果列表

    Example:
        semantic = [RetrievalResult(id="a", text="...", fact_type="world", score=0.9)]
        keyword  = [RetrievalResult(id="b", text="...", fact_type="world", score=3.2)]
        graph    = [RetrievalResult(id="a", text="...", fact_type="world", score=0.8)]

        merged = reciprocal_rank_fusion({
            "semantic": semantic,
            "keyword": keyword,
            "graph": graph,
        })
        # "a" 出现在 semantic + graph 两路 → 分数更高
    """
    rrf_scores: dict[str, float] = {}
    source_ranks: dict[str, dict[str, int]] = {}
    first_seen: dict[str, RetrievalResult] = {}

    for source_name, results in result_lists.items():
        for rank, result in enumerate(results, start=1):
            doc_id = result.id

            if doc_id not in first_seen:
                first_seen[doc_id] = result
                rrf_scores[doc_id] = 0.0
                source_ranks[doc_id] = {}

            rrf_scores[doc_id] += 1.0 / (k + rank)
            source_ranks[doc_id][source_name] = rank

    # 按 RRF 分数降序排列
    sorted_ids = sorted(rrf_scores.keys(), key=lambda x: rrf_scores[x], reverse=True)

    return [
        MergedCandidate(
            result=first_seen[doc_id],
            rrf_score=rrf_scores[doc_id],
            rrf_rank=rrf_rank,
            source_ranks=source_ranks[doc_id],
        )
        for rrf_rank, doc_id in enumerate(sorted_ids, start=1)
    ]


def normalize_scores(
    results: list[dict[str, Any]],
    score_keys: list[str],
) -> list[dict[str, Any]]:
    """
    Min-Max 归一化分数到 [0, 1]。

    Args:
        results: 结果字典列表
        score_keys: 要归一化的分数字段名

    Returns:
        添加了 "{key}_normalized" 字段的结果列表
    """
    for key in score_keys:
        values = [r.get(key, 0.0) for r in results if key in r]
        if not values:
            continue

        min_val, max_val = min(values), max(values)
        delta = max_val - min_val

        for r in results:
            if key in r:
                r[f"{key}_normalized"] = (r[key] - min_val) / delta if delta > 0 else 0.5

    return results
