"""
TemporalFilter — Time-based Content Aging and Filtering
=======================================================

Filters chunks based on age (exponential decay) and importance.
Recent content (≤7d) is kept unconditionally; old content is
progressively filtered out.

Author: 清禾 (Anima AIOS v6.4.0)
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Optional

try:
    from .memory_compressor import Chunk
except ImportError:
    from memory_compressor import Chunk


# ---------------------------------------------------------------------------
# Data Structures
# ---------------------------------------------------------------------------


@dataclass
class FilterResult:
    """Result of temporal filtering."""
    kept: list[Chunk]       # chunks to keep in context
    archived: list[Chunk]   # chunks to archive (very old + low value)
    removed: list[Chunk]    # chunks to discard
    reason: dict[str, str]  # chunk_id → human-readable reason


# ---------------------------------------------------------------------------
# Chunk Wrapper (adds created_at to the core Chunk)
# ---------------------------------------------------------------------------

@dataclass
class TimestampedChunk:
    """A Chunk annotated with an explicit created_at timestamp."""
    chunk: Chunk
    created_at: datetime

    def __getattr__(self, name: str):
        # Proxy attribute access to underlying chunk for compatibility
        return getattr(self.chunk, name)


def _parse_created_at(chunk: Chunk, default: datetime) -> datetime:
    """Extract created_at from chunk or return default."""
    raw = getattr(chunk, "created_at", None)
    if raw is None:
        return default
    if isinstance(raw, datetime):
        return raw.replace(tzinfo=raw.tzinfo or timezone.utc)
    if isinstance(raw, str):
        for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S",
                    "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
            try:
                dt = datetime.strptime(raw, fmt)
                return dt.replace(tzinfo=timezone.utc)
            except ValueError:
                pass
    return default


# ---------------------------------------------------------------------------
# Main Filter
# ---------------------------------------------------------------------------


class TemporalFilter:
    """
    Time-aware content filter using exponential decay.

    Filtering rules:
    | Age range   | Policy                                          |
    |-------------|-------------------------------------------------|
    | ≤ recent_days  | 100% keep                                     |
    | 8–30 days   | Keep if importance > importance_threshold        |
    | 31–90 days  | Keep only if importance > 0.8                   |
    | > archive_days | Archive (not deleted, but not in context)    |
    """

    DECAY_CONSTANT = math.log(2) / 30.0  # half-life = 30 days

    def __init__(
        self,
        recent_days: int = 7,
        normal_days: int = 30,
        archive_days: int = 90,
    ):
        self.recent_days = recent_days
        self.normal_days = normal_days
        self.archive_days = archive_days

    def get_age_score(self, chunk: Chunk, now: Optional[datetime] = None) -> float:
        """
        Exponential decay score: 1.0 (brand new) → 0.0 (very old).

        Score = exp(-decay_constant * days_old)
        """
        now = now or datetime.now(timezone.utc)
        created = _parse_created_at(chunk, now)
        if created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)
        age = (now - created).total_seconds()
        days = age / 86400.0
        return math.exp(-self.DECAY_CONSTANT * days)

    def should_keep(
        self,
        chunk: Chunk,
        importance_threshold: float = 0.5,
        now: Optional[datetime] = None,
    ) -> bool:
        """Return True if the chunk should be kept in the main context."""
        now = now or datetime.now(timezone.utc)
        created = _parse_created_at(chunk, now)
        if created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)
        age_days = (now - created).total_seconds() / 86400.0

        if age_days <= self.recent_days:
            return True
        if age_days <= self.normal_days:
            return chunk.importance >= importance_threshold
        if age_days <= self.archive_days:
            return chunk.importance > 0.8
        return False

    def filter(
        self,
        chunks: list[Chunk],
        now: Optional[datetime] = None,
    ) -> FilterResult:
        """
        Apply temporal filtering to a list of chunks.

        Args:
            chunks: List of chunks to filter.
            now: Reference time (defaults to now).

        Returns:
            FilterResult with kept / archived / removed lists and reasons.
        """
        now = now or datetime.now(timezone.utc)
        kept: list[Chunk] = []
        archived: list[Chunk] = []
        removed: list[Chunk] = []
        reason: dict[str, str] = {}

        for chunk in chunks:
            created = _parse_created_at(chunk, now)
            if created.tzinfo is None:
                created = created.replace(tzinfo=timezone.utc)
            age_days = (now - created).total_seconds() / 86400.0

            if age_days <= self.recent_days:
                kept.append(chunk)
                reason[chunk.id] = f"recent ({age_days:.1f}d ≤ {self.recent_days}d)"
            elif age_days <= self.normal_days:
                if chunk.importance >= 0.5:
                    kept.append(chunk)
                    reason[chunk.id] = (
                        f"normal age ({age_days:.1f}d), "
                        f"importance {chunk.importance:.2f} ≥ 0.5"
                    )
                else:
                    removed.append(chunk)
                    reason[chunk.id] = (
                        f"normal age ({age_days:.1f}d), "
                        f"importance {chunk.importance:.2f} < 0.5"
                    )
            elif age_days <= self.archive_days:
                if chunk.importance > 0.8:
                    kept.append(chunk)
                    reason[chunk.id] = (
                        f"aging ({age_days:.1f}d), "
                        f"importance {chunk.importance:.2f} > 0.8"
                    )
                else:
                    archived.append(chunk)
                    reason[chunk.id] = (
                        f"aging ({age_days:.1f}d), "
                        f"importance {chunk.importance:.2f} ≤ 0.8 → archived"
                    )
            else:
                archived.append(chunk)
                reason[chunk.id] = (
                    f"expired ({age_days:.1f}d > {self.archive_days}d) → archived"
                )

        return FilterResult(
            kept=kept,
            archived=archived,
            removed=removed,
            reason=reason,
        )
