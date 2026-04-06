"""
Observation 合并 Prompt + 策略 - 从 Hindsight 提取并适配 Anima

原始来源：vectorize-io/hindsight consolidation/prompts.py + consolidator.py (MIT License)
适配：清禾 @ 2026-04-06
改动：移除 PostgreSQL/asyncpg 依赖，使用纯 Python 数据结构
"""

from dataclasses import dataclass, field


# ============================================================
# 合并操作数据结构
# ============================================================

@dataclass
class CreateAction:
    """创建新 Observation"""
    text: str                          # Observation 文本（干净散文，不含元数据）
    source_fact_ids: list[str]         # 支撑事实 ID 列表


@dataclass
class UpdateAction:
    """更新已有 Observation"""
    text: str                          # 更新后的文本
    observation_id: str                # 被更新的 Observation ID
    source_fact_ids: list[str]         # 新增支撑事实 ID 列表


@dataclass
class DeleteAction:
    """删除已失效 Observation"""
    observation_id: str


@dataclass
class ConsolidationResult:
    """合并结果"""
    creates: list[CreateAction] = field(default_factory=list)
    updates: list[UpdateAction] = field(default_factory=list)
    deletes: list[DeleteAction] = field(default_factory=list)


# ============================================================
# 合并 Prompt（核心，兼容任意 LLM）
# ============================================================

DEFAULT_MISSION = (
    "Track every detail: names, numbers, dates, places, and relationships. "
    "Prefer specifics over abstractions, never generalise."
)

PROCESSING_RULES = """Processing rules (always apply):
- REDUNDANT: same info worded differently → UPDATE the existing observation.
- CONTRADICTION/UPDATE: capture both states with temporal markers ("used to X, now Y").
- RESOLVE REFERENCES: when a new fact provides a concrete value resolving a vague placeholder 
  (e.g. "home country", "hometown"), UPDATE the observation to embed the resolved value explicitly.
  Example: new fact "grandma in Sweden" + existing "moved from her home country" → update to "home country is Sweden".
- NEVER merge observations about different people or unrelated topics."""

OUTPUT_FORMAT = """
Output a JSON object with three arrays:

{{"creates": [{{"text": "clean observation text", "source_fact_ids": ["uuid1", "uuid2"]}}],
  "updates": [{{"text": "updated observation text", "observation_id": "existing-uuid", "source_fact_ids": ["uuid3"]}}],
  "deletes": [{{"observation_id": "obsolete-uuid"}}]}}

Rules:
- "source_fact_ids": use EXACT UUID strings from NEW FACTS
- "observation_id": use EXACT UUID from EXISTING OBSERVATIONS  
- One create/update may reference multiple facts when they jointly support the observation
- "deletes": only when an observation is directly superseded or contradicted
- Return {{"creates": [], "updates": [], "deletes": []}} if nothing durable is found
- Write clean prose — NEVER copy raw fact lines or metadata"""


def build_consolidation_prompt(
    new_facts: list[dict],
    existing_observations: list[dict],
    mission: str | None = None,
) -> str:
    """
    构建合并 Prompt。

    Args:
        new_facts: 新事实列表 [{"id": "uuid", "text": "...", "entities": [...]}]
        existing_observations: 现有 Observations [{"id": "uuid", "text": "...", "proof_count": N}]
        mission: 自定义使命（影响合并策略）

    Returns:
        完整的 LLM Prompt
    """
    mission_text = mission or DEFAULT_MISSION

    # 格式化新事实
    facts_text = "\n".join(
        f'[{f["id"]}] {f["text"]}'
        + (f' | Entities: {", ".join(f.get("entities", []))}' if f.get("entities") else "")
        for f in new_facts
    )

    # 格式化现有 Observations
    if existing_observations:
        obs_text = "\n".join(
            f'  {{"id": "{o["id"]}", "text": "{o["text"]}", "proof_count": {o.get("proof_count", 0)}}}'
            for o in existing_observations
        )
        obs_text = f"[\n{obs_text}\n]"
    else:
        obs_text = "[]"

    return (
        "You are a memory consolidation system. Synthesize facts into observations "
        "and merge with existing observations when appropriate.\n\n"
        f"## MISSION\n{mission_text}\n\n"
        f"{PROCESSING_RULES}\n\n"
        f"NEW FACTS:\n{facts_text}\n\n"
        f"EXISTING OBSERVATIONS:\n{obs_text}\n\n"
        f"{OUTPUT_FORMAT}"
    )
