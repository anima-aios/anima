#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Anima-AIOS v6.4.0 - TemporalFilter Tests
"""

import sys
import unittest
from pathlib import Path
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(Path(__file__).parent.parent / 'core'))

from temporal_filter import (
    TemporalFilter, FilterResult,
    _parse_created_at, TimestampedChunk
)
from memory_compressor import Chunk


# ---------------------------------------------------------------------------
# Constants & Helpers
# ---------------------------------------------------------------------------

NOW = datetime(2026, 4, 2, 12, 0, 0, tzinfo=timezone.utc)


def make_chunk(
    chunk_id: str,
    content: str = "test content",
    importance: float = 0.5,
    tokens: int = 10,
    days_ago: float = 0.0,
) -> Chunk:
    """Create a Chunk with created_at set to N days before NOW."""
    created = NOW - timedelta(days=days_ago)
    chunk = Chunk(
        id=chunk_id,
        content=content,
        start_pos=0,
        end_pos=len(content),
        tokens=tokens,
        importance=importance,
    )
    object.__setattr__(chunk, "created_at", created.isoformat())
    return chunk


# ---------------------------------------------------------------------------
# Parse / Helper Tests
# ---------------------------------------------------------------------------

class TestParseCreatedAt(unittest.TestCase):

    def test_iso_format_with_tz(self):
        chunk = Chunk(id="x", content="x", start_pos=0, end_pos=1, tokens=1, importance=0.5)
        object.__setattr__(chunk, "created_at", "2026-04-01T10:00:00+08:00")
        dt = _parse_created_at(chunk, NOW)
        self.assertEqual(dt.year, 2026)
        self.assertEqual(dt.month, 4)
        self.assertEqual(dt.day, 1)

    def test_iso_format_no_tz(self):
        chunk = Chunk(id="x", content="x", start_pos=0, end_pos=1, tokens=1, importance=0.5)
        object.__setattr__(chunk, "created_at", "2026-04-01T10:00:00")
        dt = _parse_created_at(chunk, NOW)
        self.assertEqual(dt.year, 2026)

    def test_date_only_format(self):
        chunk = Chunk(id="x", content="x", start_pos=0, end_pos=1, tokens=1, importance=0.5)
        object.__setattr__(chunk, "created_at", "2026-04-01")
        dt = _parse_created_at(chunk, NOW)
        self.assertEqual(dt.year, 2026)

    def test_missing_created_at(self):
        chunk = Chunk(id="x", content="x", start_pos=0, end_pos=1, tokens=1, importance=0.5)
        dt = _parse_created_at(chunk, NOW)
        self.assertEqual(dt, NOW)


# ---------------------------------------------------------------------------
# Age Score Tests
# ---------------------------------------------------------------------------

class TestAgeScore(unittest.TestCase):

    def setUp(self):
        self.f = TemporalFilter()

    def test_brand_new_is_one(self):
        chunk = make_chunk("c1", days_ago=0.0)
        score = self.f.get_age_score(chunk, now=NOW)
        self.assertAlmostEqual(score, 1.0, places=2)

    def test_half_life_30_days(self):
        chunk = make_chunk("c1", days_ago=30.0)
        score = self.f.get_age_score(chunk, now=NOW)
        self.assertAlmostEqual(score, 0.5, places=2)

    def test_60_days_approx_quarter(self):
        chunk = make_chunk("c1", days_ago=60.0)
        score = self.f.get_age_score(chunk, now=NOW)
        self.assertAlmostEqual(score, 0.25, places=2)

    def test_very_old_approaches_zero(self):
        chunk = make_chunk("c1", days_ago=300.0)
        score = self.f.get_age_score(chunk, now=NOW)
        self.assertLess(score, 0.01)


# ---------------------------------------------------------------------------
# Should Keep Tests
# ---------------------------------------------------------------------------

class TestShouldKeep(unittest.TestCase):

    def setUp(self):
        self.f = TemporalFilter()

    def test_recent_always_kept(self):
        chunk = make_chunk("c1", days_ago=3.0, importance=0.1)
        self.assertTrue(self.f.should_keep(chunk, now=NOW))

    def test_normal_age_low_importance_removed(self):
        chunk = make_chunk("c1", days_ago=15.0, importance=0.3)
        self.assertFalse(self.f.should_keep(chunk, importance_threshold=0.5, now=NOW))

    def test_normal_age_high_importance_kept(self):
        chunk = make_chunk("c1", days_ago=15.0, importance=0.7)
        self.assertTrue(self.f.should_keep(chunk, importance_threshold=0.5, now=NOW))

    def test_aging_requires_high_importance(self):
        chunk = make_chunk("c1", days_ago=50.0, importance=0.85)
        self.assertTrue(self.f.should_keep(chunk, now=NOW))

    def test_aging_below_threshold_removed(self):
        chunk = make_chunk("c1", days_ago=50.0, importance=0.7)
        self.assertFalse(self.f.should_keep(chunk, now=NOW))

    def test_expired_never_kept(self):
        chunk = make_chunk("c1", days_ago=100.0, importance=1.0)
        self.assertFalse(self.f.should_keep(chunk, now=NOW))

    def test_boundary_recent_vs_normal(self):
        # exactly 7 days → recent → kept
        chunk7 = make_chunk("c7", days_ago=7.0, importance=0.0)
        self.assertTrue(self.f.should_keep(chunk7, now=NOW))
        # exactly 8 days → normal → needs importance >= 0.5
        chunk8 = make_chunk("c8", days_ago=8.0, importance=0.3)
        self.assertFalse(self.f.should_keep(chunk8, importance_threshold=0.5, now=NOW))


# ---------------------------------------------------------------------------
# Full Filter Tests
# ---------------------------------------------------------------------------

class TestFilterResult(unittest.TestCase):

    def setUp(self):
        self.f = TemporalFilter()

    def test_all_recent_kept(self):
        chunks = [
            make_chunk("c1", days_ago=1.0),
            make_chunk("c2", days_ago=2.0),
        ]
        result = self.f.filter(chunks, now=NOW)
        self.assertEqual(len(result.kept), 2)
        self.assertEqual(len(result.archived), 0)
        self.assertEqual(len(result.removed), 0)

    def test_normal_age_filtered(self):
        chunks = [
            make_chunk("c1", days_ago=15.0, importance=0.7),
            make_chunk("c2", days_ago=15.0, importance=0.3),
        ]
        result = self.f.filter(chunks, now=NOW)
        self.assertEqual(len(result.kept), 1)
        self.assertEqual(len(result.removed), 1)

    def test_aging_archived(self):
        chunks = [
            make_chunk("c1", days_ago=50.0, importance=0.9),
            make_chunk("c2", days_ago=50.0, importance=0.5),
        ]
        result = self.f.filter(chunks, now=NOW)
        self.assertEqual(len(result.kept), 1)
        self.assertEqual(len(result.archived), 1)

    def test_expired_archived(self):
        chunks = [make_chunk("c1", days_ago=120.0, importance=1.0)]
        result = self.f.filter(chunks, now=NOW)
        self.assertEqual(len(result.kept), 0)
        self.assertEqual(len(result.archived), 1)
        self.assertEqual(len(result.removed), 0)

    def test_empty_input(self):
        result = self.f.filter([], now=NOW)
        self.assertEqual(len(result.kept), 0)
        self.assertEqual(len(result.archived), 0)
        self.assertEqual(len(result.removed), 0)

    def test_reasons_populated(self):
        chunk = make_chunk("test_chunk", days_ago=1.0)
        result = self.f.filter([chunk], now=NOW)
        self.assertIn("test_chunk", result.reason)
        self.assertIn("recent", result.reason["test_chunk"])


# ---------------------------------------------------------------------------
# Custom Parameters Tests
# ---------------------------------------------------------------------------

class TestCustomParams(unittest.TestCase):

    def test_custom_day_thresholds(self):
        # recent=3, normal=14, archive=30
        f = TemporalFilter(recent_days=3, normal_days=14, archive_days=30)
        # 5 days old → normal tier, importance 0.6 >= 0.5 → kept
        chunk1 = make_chunk("c1", days_ago=5.0, importance=0.6)
        self.assertTrue(f.should_keep(chunk1, importance_threshold=0.5, now=NOW))
        # 20 days old → aging tier (14 < 20 <= 30), importance 0.9 > 0.8 → kept
        chunk2 = make_chunk("c2", days_ago=20.0, importance=0.9)
        self.assertTrue(f.should_keep(chunk2, now=NOW))

    def test_zero_archive_days(self):
        """If archive_days == normal_days, normal period effectively skipped."""
        f = TemporalFilter(recent_days=7, normal_days=7, archive_days=7)
        # 10 days old > archive_days → should_keep = False
        chunk = make_chunk("c1", days_ago=10.0, importance=1.0)
        self.assertFalse(f.should_keep(chunk, now=NOW))


# ---------------------------------------------------------------------------
# Edge Cases
# ---------------------------------------------------------------------------

class TestTemporalEdgeCases(unittest.TestCase):

    def test_future_dated_chunk(self):
        """Future timestamps treated as brand new."""
        f = TemporalFilter()
        chunk = make_chunk("c1", days_ago=-5.0)  # 5 days in future
        # created_at = NOW + 5 days → age_days = -5 → should_keep = True
        self.assertTrue(f.should_keep(chunk, now=NOW))

    def test_boundary_values(self):
        f = TemporalFilter(recent_days=7, normal_days=30, archive_days=90)
        # day 7 exactly → recent → kept
        c7 = make_chunk("c7", days_ago=7.0)
        self.assertTrue(f.should_keep(c7, now=NOW))
        # day 8 → normal tier, importance 0.3 < 0.5 → removed
        c8 = make_chunk("c8", days_ago=8.0, importance=0.3)
        self.assertFalse(f.should_keep(c8, importance_threshold=0.5, now=NOW))
        # day 30 → normal tier boundary, importance 0.6 >= 0.5 → kept
        c30 = make_chunk("c30", days_ago=30.0, importance=0.6)
        self.assertTrue(f.should_keep(c30, importance_threshold=0.5, now=NOW))
        # day 31 → aging tier, importance 0.9 > 0.8 → kept
        c31 = make_chunk("c31", days_ago=31.0, importance=0.9)
        self.assertTrue(f.should_keep(c31, now=NOW))


if __name__ == "__main__":
    unittest.main()
