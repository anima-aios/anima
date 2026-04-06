"""
Anima v6.5 存储层 — SQLite + Qdrant 本地文件模式

架构决策（立文确认 2026-04-06）：
- SQLite: 画像、实体、事实元数据、图关系、Observation
- Qdrant: 记忆向量（语义检索）
- 文件系统: MEMORY.md / SOUL.md（人类可读兜底）
"""

import json
import logging
import sqlite3
import uuid
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Generator

logger = logging.getLogger(__name__)

# ============================================================
# 数据模型
# ============================================================

@dataclass
class MemoryFact:
    """记忆事实"""
    id: str = ""
    text: str = ""
    fact_type: str = "world"
    agent_id: str = ""
    entities: list[str] = field(default_factory=list)
    occurred_start: str | None = None
    occurred_end: str | None = None
    where: str | None = None
    tags: list[str] = field(default_factory=list)
    source: str = ""
    created_at: str = ""

    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())
        if not self.created_at:
            self.created_at = datetime.now().isoformat()


@dataclass
class Observation:
    """合并后的观察"""
    id: str = ""
    text: str = ""
    agent_id: str = ""
    proof_count: int = 0
    source_fact_ids: list[str] = field(default_factory=list)
    occurred_start: str | None = None
    occurred_end: str | None = None
    history: list[dict] = field(default_factory=list)
    created_at: str = ""
    updated_at: str = ""

    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())
        now = datetime.now().isoformat()
        if not self.created_at:
            self.created_at = now
        if not self.updated_at:
            self.updated_at = now


@dataclass
class CognitiveProfile:
    """认知画像"""
    id: str = ""
    agent_id: str = ""
    technical: float = 50.0
    communication: float = 50.0
    creativity: float = 50.0
    execution: float = 50.0
    growth: float = 50.0
    overall_score: float = 50.0
    level: int = 1
    exp: int = 0
    created_at: str = ""

    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())
        if not self.created_at:
            self.created_at = datetime.now().isoformat()


# ============================================================
# SQLite Schema
# ============================================================

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS memory_facts (
    id TEXT PRIMARY KEY,
    text TEXT NOT NULL,
    fact_type TEXT NOT NULL DEFAULT 'world',
    agent_id TEXT NOT NULL,
    entities TEXT DEFAULT '[]',
    occurred_start TEXT,
    occurred_end TEXT,
    location TEXT,
    tags TEXT DEFAULT '[]',
    source TEXT DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS observations (
    id TEXT PRIMARY KEY,
    text TEXT NOT NULL,
    agent_id TEXT NOT NULL,
    proof_count INTEGER DEFAULT 0,
    source_fact_ids TEXT DEFAULT '[]',
    occurred_start TEXT,
    occurred_end TEXT,
    history TEXT DEFAULT '[]',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS cognitive_profiles (
    id TEXT PRIMARY KEY,
    agent_id TEXT NOT NULL,
    technical REAL DEFAULT 50.0,
    communication REAL DEFAULT 50.0,
    creativity REAL DEFAULT 50.0,
    execution REAL DEFAULT 50.0,
    growth REAL DEFAULT 50.0,
    overall_score REAL DEFAULT 50.0,
    level INTEGER DEFAULT 1,
    exp INTEGER DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS entities (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    entity_type TEXT DEFAULT 'person',
    aliases TEXT DEFAULT '[]',
    mention_count INTEGER DEFAULT 0,
    metadata TEXT DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS entity_links (
    source_id TEXT NOT NULL,
    target_id TEXT NOT NULL,
    link_type TEXT NOT NULL,
    weight REAL DEFAULT 1.0,
    metadata TEXT DEFAULT '{}',
    created_at TEXT NOT NULL,
    PRIMARY KEY (source_id, target_id, link_type)
);

CREATE TABLE IF NOT EXISTS profile_history (
    id TEXT PRIMARY KEY,
    agent_id TEXT NOT NULL,
    dimension TEXT NOT NULL,
    old_value REAL,
    new_value REAL,
    reason TEXT,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_facts_agent ON memory_facts(agent_id);
CREATE INDEX IF NOT EXISTS idx_facts_type ON memory_facts(fact_type);
CREATE INDEX IF NOT EXISTS idx_facts_created ON memory_facts(created_at);
CREATE INDEX IF NOT EXISTS idx_obs_agent ON observations(agent_id);
CREATE INDEX IF NOT EXISTS idx_profiles_agent ON cognitive_profiles(agent_id);
CREATE INDEX IF NOT EXISTS idx_links_source ON entity_links(source_id);
CREATE INDEX IF NOT EXISTS idx_links_target ON entity_links(target_id);
CREATE INDEX IF NOT EXISTS idx_history_agent ON profile_history(agent_id);
"""


# ============================================================
# AnimaDB — 统一存储接口
# ============================================================

class AnimaDB:
    """
    Anima 统一数据库。

    用法：
        db = AnimaDB("~/.anima/anima.db")
        db.save_fact(MemoryFact(text="Alice works at Google", agent_id="清禾"))
        facts = db.get_facts(agent_id="清禾", fact_type="world")
    """

    def __init__(self, db_path: str | Path = "~/.anima/anima.db"):
        self.db_path = Path(db_path).expanduser()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    @contextmanager
    def _conn(self) -> Generator[sqlite3.Connection, None, None]:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_db(self):
        with self._conn() as conn:
            conn.executescript(SCHEMA_SQL)
        logger.info(f"AnimaDB initialized at {self.db_path}")

    # ==================== Facts ====================

    def save_fact(self, fact: MemoryFact) -> str:
        with self._conn() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO memory_facts VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (fact.id, fact.text, fact.fact_type, fact.agent_id,
                 json.dumps(fact.entities, ensure_ascii=False),
                 fact.occurred_start, fact.occurred_end, fact.where,
                 json.dumps(fact.tags, ensure_ascii=False),
                 fact.source, fact.created_at),
            )
        return fact.id

    def save_facts_batch(self, facts: list[MemoryFact]) -> list[str]:
        with self._conn() as conn:
            conn.executemany(
                "INSERT OR REPLACE INTO memory_facts VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                [(f.id, f.text, f.fact_type, f.agent_id,
                  json.dumps(f.entities, ensure_ascii=False),
                  f.occurred_start, f.occurred_end, f.where,
                  json.dumps(f.tags, ensure_ascii=False),
                  f.source, f.created_at) for f in facts],
            )
        return [f.id for f in facts]

    def get_facts(
        self,
        agent_id: str | None = None,
        fact_type: str | None = None,
        limit: int = 100,
        since: str | None = None,
    ) -> list[MemoryFact]:
        conditions, params = [], []
        if agent_id:
            conditions.append("agent_id = ?")
            params.append(agent_id)
        if fact_type:
            conditions.append("fact_type = ?")
            params.append(fact_type)
        if since:
            conditions.append("created_at >= ?")
            params.append(since)

        where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
        with self._conn() as conn:
            rows = conn.execute(
                f"SELECT * FROM memory_facts {where} ORDER BY created_at DESC LIMIT ?",
                params + [limit],
            ).fetchall()
        return [self._row_to_fact(r) for r in rows]

    def count_facts(self, agent_id: str | None = None) -> int:
        with self._conn() as conn:
            if agent_id:
                row = conn.execute("SELECT COUNT(*) FROM memory_facts WHERE agent_id = ?", (agent_id,)).fetchone()
            else:
                row = conn.execute("SELECT COUNT(*) FROM memory_facts").fetchone()
        return row[0]

    # ==================== Observations ====================

    def save_observation(self, obs: Observation) -> str:
        with self._conn() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO observations VALUES (?,?,?,?,?,?,?,?,?,?)",
                (obs.id, obs.text, obs.agent_id, obs.proof_count,
                 json.dumps(obs.source_fact_ids), obs.occurred_start, obs.occurred_end,
                 json.dumps(obs.history, ensure_ascii=False),
                 obs.created_at, obs.updated_at),
            )
        return obs.id

    def get_observations(self, agent_id: str, limit: int = 100) -> list[Observation]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM observations WHERE agent_id = ? ORDER BY updated_at DESC LIMIT ?",
                (agent_id, limit),
            ).fetchall()
        return [self._row_to_observation(r) for r in rows]

    def update_observation(self, obs_id: str, text: str, new_fact_ids: list[str]):
        now = datetime.now().isoformat()
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM observations WHERE id = ?", (obs_id,)).fetchone()
            if not row:
                return
            old_ids = json.loads(row["source_fact_ids"])
            merged_ids = list(set(old_ids + new_fact_ids))
            history = json.loads(row["history"])
            history.append({"old_text": row["text"], "new_text": text, "date": now})
            conn.execute(
                "UPDATE observations SET text=?, proof_count=?, source_fact_ids=?, history=?, updated_at=? WHERE id=?",
                (text, len(merged_ids), json.dumps(merged_ids), json.dumps(history, ensure_ascii=False), now, obs_id),
            )

    def delete_observation(self, obs_id: str):
        with self._conn() as conn:
            conn.execute("DELETE FROM observations WHERE id = ?", (obs_id,))

    # ==================== Cognitive Profiles ====================

    def save_profile(self, profile: CognitiveProfile) -> str:
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO cognitive_profiles VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (profile.id, profile.agent_id, profile.technical, profile.communication,
                 profile.creativity, profile.execution, profile.growth,
                 profile.overall_score, profile.level, profile.exp, profile.created_at),
            )
        return profile.id

    def get_latest_profile(self, agent_id: str) -> CognitiveProfile | None:
        with self._conn() as conn:
            row = conn.execute(
                "SELECT * FROM cognitive_profiles WHERE agent_id = ? ORDER BY created_at DESC LIMIT 1",
                (agent_id,),
            ).fetchone()
        return self._row_to_profile(row) if row else None

    def get_team_ranking(self) -> list[CognitiveProfile]:
        with self._conn() as conn:
            rows = conn.execute("""
                SELECT * FROM cognitive_profiles cp
                WHERE created_at = (SELECT MAX(created_at) FROM cognitive_profiles WHERE agent_id = cp.agent_id)
                ORDER BY overall_score DESC
            """).fetchall()
        return [self._row_to_profile(r) for r in rows]

    # ==================== Entity Links ====================

    def save_link(self, source_id: str, target_id: str, link_type: str, weight: float = 1.0, metadata: dict | None = None):
        with self._conn() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO entity_links VALUES (?,?,?,?,?,?)",
                (source_id, target_id, link_type, weight,
                 json.dumps(metadata or {}), datetime.now().isoformat()),
            )

    def get_links(self, memory_id: str) -> list[dict]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM entity_links WHERE source_id = ? OR target_id = ?",
                (memory_id, memory_id),
            ).fetchall()
        return [dict(r) for r in rows]

    # ==================== Stats ====================

    def stats(self) -> dict:
        with self._conn() as conn:
            facts = conn.execute("SELECT COUNT(*) FROM memory_facts").fetchone()[0]
            obs = conn.execute("SELECT COUNT(*) FROM observations").fetchone()[0]
            profiles = conn.execute("SELECT COUNT(*) FROM cognitive_profiles").fetchone()[0]
            entities = conn.execute("SELECT COUNT(*) FROM entities").fetchone()[0]
            links = conn.execute("SELECT COUNT(*) FROM entity_links").fetchone()[0]
        return {
            "facts": facts, "observations": obs, "profiles": profiles,
            "entities": entities, "links": links,
            "db_size_kb": round(self.db_path.stat().st_size / 1024, 1),
        }

    # ==================== 内部方法 ====================

    @staticmethod
    def _row_to_fact(row) -> MemoryFact:
        return MemoryFact(
            id=row["id"], text=row["text"], fact_type=row["fact_type"],
            agent_id=row["agent_id"],
            entities=json.loads(row["entities"]),
            occurred_start=row["occurred_start"], occurred_end=row["occurred_end"],
            where=row["location"],
            tags=json.loads(row["tags"]),
            source=row["source"], created_at=row["created_at"],
        )

    @staticmethod
    def _row_to_observation(row) -> Observation:
        return Observation(
            id=row["id"], text=row["text"], agent_id=row["agent_id"],
            proof_count=row["proof_count"],
            source_fact_ids=json.loads(row["source_fact_ids"]),
            occurred_start=row["occurred_start"], occurred_end=row["occurred_end"],
            history=json.loads(row["history"]),
            created_at=row["created_at"], updated_at=row["updated_at"],
        )

    @staticmethod
    def _row_to_profile(row) -> CognitiveProfile:
        return CognitiveProfile(
            id=row["id"], agent_id=row["agent_id"],
            technical=row["technical"], communication=row["communication"],
            creativity=row["creativity"], execution=row["execution"],
            growth=row["growth"], overall_score=row["overall_score"],
            level=row["level"], exp=row["exp"], created_at=row["created_at"],
        )
