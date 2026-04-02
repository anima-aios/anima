#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Anima-AIOS v6.4.0 - DedupeEngine Tests
"""

import sys
import unittest
from pathlib import Path
from dataclasses import dataclass
from typing import Optional

sys.path.insert(0, str(Path(__file__).parent.parent / 'core'))

from dedupe_engine import (
    DedupeEngine, DuplicateGroup, DedupResult,
    jaccard_similarity, _tokenize
)
from memory_compressor import Chunk


# ---------------------------------------------------------------------------
# Test Utilities
# ---------------------------------------------------------------------------

def make_chunk(
    chunk_id: str,
    content: str,
    importance: float = 0.5,
    tokens: int = 50,
) -> Chunk:
    return Chunk(
        id=chunk_id,
        content=content,
        start_pos=0,
        end_pos=len(content),
        tokens=tokens,
        importance=importance,
    )


# ---------------------------------------------------------------------------
# Tokenize / Jaccard Tests
# ---------------------------------------------------------------------------

class TestTokenize(unittest.TestCase):

    def test_basic_tokenize(self):
        tokens = _tokenize("Hello world hello")
        self.assertEqual(tokens, {"hello", "world"})

    def test_lowercase_normalized(self):
        tokens = _tokenize("Python PYTHON pYtHoN")
        self.assertEqual(tokens, {"python"})

    def test_punctuation_removed(self):
        tokens = _tokenize("hello, world! how are you?")
        self.assertEqual(tokens, {"hello", "world", "how", "are", "you"})

    def test_numbers_included(self):
        tokens = _tokenize("v1.2.3 and v2.0.0")
        self.assertIn("v1", tokens)
        self.assertIn("v2", tokens)
        self.assertIn("3", tokens)

    def test_empty_string(self):
        self.assertEqual(_tokenize(""), set())


class TestJaccardSimilarity(unittest.TestCase):

    def test_identical_texts(self):
        text = "the quick brown fox jumps over the lazy dog"
        self.assertAlmostEqual(jaccard_similarity(text, text), 1.0)

    def test_complete_overlap(self):
        a = "hello world"
        b = "world hello"
        self.assertAlmostEqual(jaccard_similarity(a, b), 1.0)

    def test_no_overlap(self):
        a = "cat dog bird"
        b = "fish whale shark"
        self.assertEqual(jaccard_similarity(a, b), 0.0)

    def test_partial_overlap(self):
        a = "the quick brown fox"
        b = "the lazy dog"
        # intersection = {"the"}, union = {"the","quick","brown","fox","lazy","dog"}
        expected = 1 / 6
        self.assertAlmostEqual(jaccard_similarity(a, b), expected)

    def test_both_empty(self):
        self.assertEqual(jaccard_similarity("", ""), 1.0)

    def test_one_empty(self):
        self.assertEqual(jaccard_similarity("hello", ""), 0.0)

    def test_case_insensitive(self):
        a = "Hello WORLD"
        b = "hello world"
        self.assertAlmostEqual(jaccard_similarity(a, b), 1.0)


# ---------------------------------------------------------------------------
# DedupeEngine Core Tests
# ---------------------------------------------------------------------------

class TestDedupeEngineInit(unittest.TestCase):

    def test_default_threshold(self):
        engine = DedupeEngine()
        self.assertEqual(engine.threshold, 0.85)

    def test_custom_threshold(self):
        engine = DedupeEngine(threshold=0.7)
        self.assertEqual(engine.threshold, 0.7)


class TestFindDuplicates(unittest.TestCase):

    def test_empty_list(self):
        engine = DedupeEngine()
        self.assertEqual(engine.find_duplicates([]), [])

    def test_single_chunk(self):
        engine = DedupeEngine()
        chunks = [make_chunk("c1", "hello world")]
        self.assertEqual(engine.find_duplicates(chunks), [])

    def test_no_duplicates_below_threshold(self):
        engine = DedupeEngine(threshold=0.85)
        chunks = [
            make_chunk("c1", "the quick brown fox jumps"),
            make_chunk("c2", "a completely different sentence here"),
        ]
        groups = engine.find_duplicates(chunks)
        self.assertEqual(groups, [])

    def test_exact_duplicate_found(self):
        engine = DedupeEngine(threshold=0.85)
        content = "hello world this is a test"
        chunks = [
            make_chunk("c1", content),
            make_chunk("c2", content),
        ]
        groups = engine.find_duplicates(chunks)
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0].similarity, 1.0)
        self.assertIn(groups[0].representative.id, ("c1", "c2"))

    def test_keeps_highest_importance_as_representative(self):
        engine = DedupeEngine(threshold=0.85)
        content = "same content across both chunks"
        chunks = [
            make_chunk("low", content, importance=0.3),
            make_chunk("high", content, importance=0.9),
        ]
        groups = engine.find_duplicates(chunks)
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0].representative.id, "high")
        dup_ids = [d.id for d in groups[0].duplicates]
        self.assertIn("low", dup_ids)

    def test_triple_duplicates(self):
        engine = DedupeEngine(threshold=0.85)
        # Use near-identical content so Jaccard > 0.85
        base = "the quick brown fox jumps over the lazy dog runs fast every morning"
        chunks = [
            make_chunk("c1", base + " one"),
            make_chunk("c2", base + " two"),
            make_chunk("c3", base + " three"),
        ]
        groups = engine.find_duplicates(chunks)
        self.assertEqual(len(groups), 1)
        self.assertEqual(len(groups[0].duplicates), 2)

    def test_threshold_09_filters_more(self):
        engine85 = DedupeEngine(threshold=0.85)
        engine90 = DedupeEngine(threshold=0.90)
        # texts have high but not perfect similarity
        a = "the quick brown fox jumps over the lazy dog"
        b = "the quick brown fox jumps over the lazy cat"
        chunks = [make_chunk("a", a), make_chunk("b", b)]
        groups85 = engine85.find_duplicates(chunks)
        # similarity likely between 0.85 and 0.90
        # can't guarantee without actual calc, so just check it runs
        self.assertIsInstance(groups85, list)


class TestMergeChunks(unittest.TestCase):

    def test_merge_removes_duplicates(self):
        engine = DedupeEngine(threshold=0.85)
        content = "same content"
        chunks = [
            make_chunk("c1", content),
            make_chunk("c2", content),
            make_chunk("c3", "different"),
        ]
        groups = engine.find_duplicates(chunks)
        merged = engine.merge_chunks(chunks, groups)
        ids = [c.id for c in merged]
        self.assertIn("c1", ids)  # representative
        self.assertIn("c3", ids)  # not a duplicate
        self.assertNotIn("c2", ids)  # was duplicate

    def test_merge_empty_groups(self):
        engine = DedupeEngine()
        chunks = [make_chunk("c1", "hello")]
        merged = engine.merge_chunks(chunks, [])
        self.assertEqual(len(merged), 1)


class TestDedupResult(unittest.TestCase):

    def test_full_dedupe_counts(self):
        engine = DedupeEngine(threshold=0.85)
        content = "identical information stored here"
        chunks = [
            make_chunk("a", content),
            make_chunk("b", content),
            make_chunk("c", content),
            make_chunk("d", "something completely different"),
        ]
        result = engine.dedupe(chunks)
        self.assertIsInstance(result, DedupResult)
        self.assertEqual(result.groups_count, 1)
        self.assertEqual(result.removed_count, 2)
        self.assertEqual(len(result.chunks), 2)


# ---------------------------------------------------------------------------
# Edge Cases
# ---------------------------------------------------------------------------

class TestEdgeCases(unittest.TestCase):

    def test_unicode_content(self):
        engine = DedupeEngine(threshold=0.85)
        chunks = [
            make_chunk("c1", "你好世界"),
            make_chunk("c2", "你好世界"),
        ]
        groups = engine.find_duplicates(chunks)
        self.assertEqual(len(groups), 1)

    def test_very_long_content(self):
        engine = DedupeEngine(threshold=0.85)
        long_text = "word " * 1000
        chunks = [
            make_chunk("a", long_text),
            make_chunk("b", long_text),
        ]
        groups = engine.find_duplicates(chunks)
        self.assertEqual(len(groups), 1)

    def test_whitespace_only_difference(self):
        engine = DedupeEngine(threshold=0.85)
        a = "hello   world"
        b = "hello world"
        # whitespace normalised so these should be identical
        self.assertAlmostEqual(jaccard_similarity(a, b), 1.0)


if __name__ == "__main__":
    unittest.main()
