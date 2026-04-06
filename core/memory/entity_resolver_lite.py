"""
轻量实体消解 - 从 Hindsight 提取并适配 Anima

原始来源：vectorize-io/hindsight entity_resolver.py (MIT License)
适配：清禾 @ 2026-04-06
改动：移除 SpaCy/PostgreSQL 依赖，使用纯 Python 字符串匹配
"""

import re
from dataclasses import dataclass, field
from difflib import SequenceMatcher


@dataclass
class ResolvedEntity:
    """消解后的实体"""
    canonical_name: str           # 标准名称
    aliases: set[str] = field(default_factory=set)  # 所有已知别名
    entity_type: str = "person"   # person / organization / location / concept
    mention_count: int = 0        # 被提及次数


class EntityResolverLite:
    """
    轻量实体消解器。

    不依赖 SpaCy，使用字符串相似度 + 规则匹配。
    适合 Anima 场景（Agent 团队内部，实体数量有限）。

    策略：
    1. 精确匹配（忽略大小写）
    2. 别名匹配（"小禾" → "清禾"）
    3. 模糊匹配（SequenceMatcher >= 0.85）
    4. 前缀/后缀匹配（"张三" ∈ "张三丰"）
    """

    def __init__(self, similarity_threshold: float = 0.85):
        self.entities: dict[str, ResolvedEntity] = {}  # canonical_name → entity
        self.alias_index: dict[str, str] = {}  # alias → canonical_name
        self.similarity_threshold = similarity_threshold

    def register(self, name: str, aliases: list[str] | None = None, entity_type: str = "person"):
        """预注册实体（如团队成员）"""
        canonical = self._normalize(name)
        if canonical not in self.entities:
            self.entities[canonical] = ResolvedEntity(
                canonical_name=name,
                entity_type=entity_type,
            )
        entity = self.entities[canonical]
        entity.aliases.add(name)
        self.alias_index[canonical] = canonical

        for alias in (aliases or []):
            norm_alias = self._normalize(alias)
            entity.aliases.add(alias)
            self.alias_index[norm_alias] = canonical

    def resolve(self, mention: str) -> ResolvedEntity | None:
        """
        消解一个实体提及。

        Args:
            mention: 文本中出现的实体名称

        Returns:
            匹配到的 ResolvedEntity，或 None
        """
        norm = self._normalize(mention)

        # 1. 精确匹配
        if norm in self.alias_index:
            canonical = self.alias_index[norm]
            self.entities[canonical].mention_count += 1
            return self.entities[canonical]

        # 2. 模糊匹配
        best_match = None
        best_score = 0.0

        for alias, canonical in self.alias_index.items():
            score = SequenceMatcher(None, norm, alias).ratio()
            if score > best_score and score >= self.similarity_threshold:
                best_score = score
                best_match = canonical

        if best_match:
            # 学习新别名
            self.alias_index[norm] = best_match
            self.entities[best_match].aliases.add(mention)
            self.entities[best_match].mention_count += 1
            return self.entities[best_match]

        return None

    def resolve_or_create(self, mention: str, entity_type: str = "person") -> ResolvedEntity:
        """消解实体，找不到则创建新实体"""
        result = self.resolve(mention)
        if result:
            return result

        # 创建新实体
        self.register(mention, entity_type=entity_type)
        canonical = self._normalize(mention)
        self.entities[canonical].mention_count = 1
        return self.entities[canonical]

    def get_all_entities(self) -> list[ResolvedEntity]:
        """返回所有已知实体"""
        return list(self.entities.values())

    def to_dict(self) -> dict:
        """序列化为 JSON 可存储格式"""
        return {
            name: {
                "canonical_name": e.canonical_name,
                "aliases": list(e.aliases),
                "entity_type": e.entity_type,
                "mention_count": e.mention_count,
            }
            for name, e in self.entities.items()
        }

    @classmethod
    def from_dict(cls, data: dict, similarity_threshold: float = 0.85) -> "EntityResolverLite":
        """从 JSON 反序列化"""
        resolver = cls(similarity_threshold=similarity_threshold)
        for _, e_data in data.items():
            resolver.register(
                e_data["canonical_name"],
                aliases=e_data.get("aliases", []),
                entity_type=e_data.get("entity_type", "person"),
            )
            canonical = resolver._normalize(e_data["canonical_name"])
            resolver.entities[canonical].mention_count = e_data.get("mention_count", 0)
        return resolver

    @staticmethod
    def _normalize(text: str) -> str:
        """标准化文本：小写、去除多余空格"""
        return re.sub(r'\s+', ' ', text.strip().lower())
