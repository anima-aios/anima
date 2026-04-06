"""
事实提取 Prompt + 数据结构 - 从 Hindsight 提取并适配 Anima

原始来源：vectorize-io/hindsight retain/fact_extraction.py (MIT License)
适配：清禾 @ 2026-04-06
改动：移除 LangChain 依赖，使用纯 Pydantic 模型，Prompt 兼容任意 LLM
"""

from dataclasses import dataclass, field
from typing import Literal


@dataclass
class Entity:
    """从文本中识别的实体"""
    name: str                    # 实体名称（如 "Alice"）
    entity_type: str = "person"  # person / organization / location / concept
    aliases: list[str] = field(default_factory=list)  # 别名列表


@dataclass
class CausalRelation:
    """因果关系"""
    target_fact_index: int       # 关联的事实索引（0-based）
    relation_type: str = "caused_by"  # caused_by / enables / prevents
    strength: float = 1.0        # 关系强度 0.0-1.0


@dataclass
class ExtractedFact:
    """
    从对话中提取的结构化事实。

    combined text 格式："what | when | where | who | why"
    """
    fact: str                    # 组合事实文本
    fact_type: Literal["world", "experience", "opinion"] = "world"
    # world = 客观事实（"Alice 在 Google 工作"）
    # experience = 主观经历（"Alice 说她很累"）
    # opinion = 观点信念（"Alice 认为 Python 比 Java 好"）

    occurred_start: str | None = None  # ISO 格式开始时间
    occurred_end: str | None = None    # ISO 格式结束时间
    where: str | None = None           # 发生地点

    entities: list[Entity] = field(default_factory=list)
    causal_relations: list[CausalRelation] = field(default_factory=list)


# ============================================================
# 事实提取 Prompt（核心，兼容任意 LLM）
# ============================================================

FACT_EXTRACTION_SYSTEM_PROMPT = """You are a memory extraction system. Extract structured facts from conversations.

For each fact, determine:
1. **fact**: Combined text in format "what | when | where | who | why" (omit empty fields)
2. **fact_type**: 
   - "world" = objective facts about the world (names, jobs, relationships, events)
   - "experience" = subjective experiences, feelings, opinions expressed
   - "opinion" = beliefs, preferences, judgments
3. **occurred_start** / **occurred_end**: When this fact happened (ISO 8601 format, null if unknown)
4. **where**: Location if mentioned (null if unknown)
5. **entities**: People, organizations, locations mentioned
6. **causal_relations**: If this fact was caused by or causes another fact in the list

Rules:
- Extract EVERY distinct fact, don't merge different facts
- Preserve specific details: names, numbers, dates, places
- "what | who" is the minimum — include temporal/spatial only when stated
- For conversations, attribute facts to the correct speaker
- Resolve pronouns when context is clear ("he" → actual name)

Output as JSON array of facts."""

FACT_EXTRACTION_USER_TEMPLATE = """Extract facts from the following content:

{content}

Current date: {current_date}
Speaker (if known): {speaker}

Output a JSON array of facts with fields: fact, fact_type, occurred_start, occurred_end, where, entities, causal_relations"""


# ============================================================
# 时间表达式回退解析（不依赖 dateparser）
# ============================================================

import re
from datetime import datetime, timedelta

_RELATIVE_TIME_PATTERNS = {
    r"\blast night\b": -1,
    r"\byesterday\b": -1,
    r"\btoday\b": 0,
    r"\btomorrow\b": 1,
    r"\blast week\b": -7,
    r"\bthis week\b": 0,
    r"\bnext week\b": 7,
    r"\blast month\b": -30,
    r"\bthis month\b": 0,
    r"\bnext month\b": 30,
    r"\blast year\b": -365,
    r"\bthis year\b": 0,
    r"\bnext year\b": 365,
}


def infer_temporal_date(
    fact_text: str,
    reference_date: datetime | None = None,
) -> str | None:
    """
    从事实文本中推断时间。

    当 LLM 未能提取出具体时间时的回退机制。

    Args:
        fact_text: 事实文本
        reference_date: 参考日期（默认为今天）

    Returns:
        ISO 格式日期字符串，或 None
    """
    ref = reference_date or datetime.now()

    for pattern, delta_days in _RELATIVE_TIME_PATTERNS.items():
        if re.search(pattern, fact_text, re.IGNORECASE):
            result = ref + timedelta(days=delta_days)
            return result.strftime("%Y-%m-%d")

    return None
