"""
DedupeEngine — Jaccard-based Duplicate Detection
================================================

Uses Jaccard similarity (token sets) to detect and merge duplicate chunks.
Threshold: 0.85 (similarity > 0.85 → merge)

Author: 清禾 (Anima AIOS v6.4.0)
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Optional

try:
    from .memory_compressor import Chunk
except ImportError:
    from memory_compressor import Chunk


# ---------------------------------------------------------------------------
# Data Structures
# ---------------------------------------------------------------------------


@dataclass
class DuplicateGroup:
    """A group of duplicate chunks — one representative kept, rest removed."""
    representative: Chunk  # chunk to keep
    duplicates: list[Chunk]  # chunks to remove
    similarity: float  # Jaccard similarity score


@dataclass
class DedupResult:
    """Result of a full deduplication run."""
    chunks: list[Chunk]
    groups_count: int
    removed_count: int


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

CHARS_PER_TOKEN = 4


def _tokenize(text: str) -> set[str]:
    """Split text into a normalized token set (for Jaccard). Supports both English and Chinese."""
    text = text.lower()
    # Match English alphanumeric tokens AND Chinese character clusters
    tokens = re.findall(r"[a-z0-9]+|[\u4e00-\u9fff]+", text)
    return set(tokens)


def jaccard_similarity(text_a: str, text_b: str) -> float:
    """Compute Jaccard similarity between two texts using token sets."""
    set_a = _tokenize(text_a)
    set_b = _tokenize(text_b)
    if not set_a and not set_b:
        return 1.0
    if not set_a or not set_b:
        return 0.0
    intersection = len(set_a & set_b)
    union = len(set_a | set_b)
    return intersection / union if union > 0 else 0.0


# ---------------------------------------------------------------------------
# Main Engine
# ---------------------------------------------------------------------------


class DedupeEngine:
    """Jaccard-based duplicate detection and merging engine."""

    def __init__(self, threshold: float = 0.85):
        """
        Args:
            threshold: similarity > threshold → merge. Default 0.85.
        """
        self.threshold = threshold

    def find_duplicates(self, chunks: list[Chunk]) -> list[DuplicateGroup]:
        """
        Find all groups of duplicate chunks.

        Uses Union-Find to ensure each chunk appears in at most one group.
        Keeps the chunk with highest importance as representative.
        """
        n = len(chunks)
        if n < 2:
            return []

        # Compute pairwise similarities (O(n²))
        sim: dict[tuple[int, int], float] = {}
        for i in range(n):
            for j in range(i + 1, n):
                s = jaccard_similarity(chunks[i].content, chunks[j].content)
                if s > self.threshold:
                    sim[(i, j)] = s

        # Union-Find
        parent = list(range(n))

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(x: int, y: int):
            rx, ry = find(x), find(y)
            if rx != ry:
                parent[rx] = ry

        for (i, j) in sim:
            union(i, j)

        # Group indices by root
        groups: dict[int, list[int]] = {}
        for i in range(n):
            r = find(i)
            groups.setdefault(r, []).append(i)

        # Build DuplicateGroups
        result: list[DuplicateGroup] = []
        for indices in groups.values():
            if len(indices) < 2:
                continue
            # Representative = highest importance
            rep_idx = max(indices, key=lambda idx: chunks[idx].importance)
            dup_indices = [idx for idx in indices if idx != rep_idx]
            avg_sim = sum(sim[(min(i, j), max(i, j))] for i in indices
                          for j in indices if i < j) / max(1, len(indices) * (len(indices) - 1) // 2)
            result.append(DuplicateGroup(
                representative=chunks[rep_idx],
                duplicates=[chunks[idx] for idx in dup_indices],
                similarity=avg_sim,
            ))
        return result

    def merge_chunks(
        self,
        chunks: list[Chunk],
        duplicates: list[DuplicateGroup],
    ) -> list[Chunk]:
        """
        Remove duplicate chunks, keeping only representatives.

        Returns a new list with duplicates removed (order preserved).
        """
        dup_ids = set()
        for grp in duplicates:
            for dup in grp.duplicates:
                dup_ids.add(dup.id)
        return [c for c in chunks if c.id not in dup_ids]

    def dedupe(self, chunks: list[Chunk]) -> DedupResult:
        """
        Full deduplication pipeline.

        Returns DedupResult with deduped chunks and statistics.
        """
        groups = self.find_duplicates(chunks)
        kept = self.merge_chunks(chunks, groups)
        removed = sum(len(g.duplicates) for g in groups)
        return DedupResult(
            chunks=kept,
            groups_count=len(groups),
            removed_count=removed,
        )
