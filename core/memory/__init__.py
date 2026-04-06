"""
Anima v6.5 Memory Engine — Hindsight-inspired memory system

Core components:
- AnimaMemoryEngine: Unified retain/recall/reflect interface
- AnimaDB: SQLite storage layer
- AnimaVectorStore: Qdrant local file mode vector search
- RRF fusion: Multi-signal retrieval ranking
- Entity resolution: Canonical name mapping
- Graph expansion: Entity/semantic/causal link traversal
- Observation merge: Fact consolidation into durable observations

Usage:
    from core.memory import AnimaMemoryEngine

    engine = AnimaMemoryEngine(
        agent_id="清禾",
        llm_model="gemma4:26b",
        embed_model="nomic-embed-text",
    )
    engine.retain("Alice joined Google last spring")
    results = engine.recall("Who works at Google?")
    answer = engine.reflect("What do we know about Alice?")
"""

from .memory_engine import AnimaMemoryEngine, LLMInterface
from .storage import AnimaDB, MemoryFact, Observation, CognitiveProfile
from .vector_store import AnimaVectorStore
from .rrf_fusion import reciprocal_rank_fusion, RetrievalResult
from .entity_resolver_lite import EntityResolverLite
from .link_expansion_lite import LinkExpansionLite, MemoryUnit
from .fact_extraction_prompts import (
    ExtractedFact, Entity, CausalRelation,
    FACT_EXTRACTION_SYSTEM_PROMPT,
    FACT_EXTRACTION_USER_TEMPLATE,
)
from .observation_merge_prompts import (
    build_consolidation_prompt,
    ConsolidationResult,
)

__all__ = [
    # Main engine
    "AnimaMemoryEngine",
    "LLMInterface",
    # Storage
    "AnimaDB",
    "MemoryFact",
    "Observation",
    "CognitiveProfile",
    "AnimaVectorStore",
    # Retrieval
    "reciprocal_rank_fusion",
    "RetrievalResult",
    # Entity & Graph
    "EntityResolverLite",
    "LinkExpansionLite",
    "MemoryUnit",
    # Fact extraction
    "ExtractedFact",
    "Entity",
    "CausalRelation",
    # Observation
    "build_consolidation_prompt",
    "ConsolidationResult",
]
