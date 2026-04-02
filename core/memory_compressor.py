"""
MemoryCompressor — 5-Step Context Compression Pipeline
======================================================

Pipeline: Chunk → Dedupe → Filter → Distill → Output

Author: 清禾 (Anima AIOS v6.4.0)
"""

from __future__ import annotations

import re
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, Generator, Optional

# ---------------------------------------------------------------------------
# Data Structures
# ---------------------------------------------------------------------------


class CompressionLevel(str, Enum):
    """Compression aggressiveness."""
    LIGHT = "light"
    MEDIUM = "medium"
    AGGRESSIVE = "aggressive"


class ContentType(str, Enum):
    """Type of content being compressed."""
    AUTO = "auto"
    CHAT = "chat"
    CODE = "code"
    LOG = "log"
    TEXT = "text"


@dataclass
class Chunk:
    """A semantic block of text."""
    id: str
    content: str
    start_pos: int
    end_pos: int
    tokens: int
    importance: float  # 0.0–1.0
    is_expired: bool = False
    duplicate_of: Optional[str] = None


@dataclass
class CompressResult:
    """Result of a compression operation."""
    original_text: str
    compressed_text: str
    original_length: int
    compressed_length: int
    compression_ratio: float
    chunks_count: int
    deduped_pairs: int
    filtered_count: int
    metadata: dict = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Token Estimator (simple character-based, no external deps)
# ---------------------------------------------------------------------------

CHARS_PER_TOKEN = 4  # rough average for English; Chinese ≈ 2 chars/token


def estimate_tokens(text: str) -> int:
    """Estimate token count from text."""
    # Quick heuristic: count tokens as whitespace-separated spans
    # then blend with char-based estimate
    words = len(text.split())
    char_tokens = len(text) / CHARS_PER_TOKEN
    return max(1, int((words * 0.4 + char_tokens * 0.6)))


# ---------------------------------------------------------------------------
# Step 1 — Chunk
# ---------------------------------------------------------------------------

# Patterns that indicate semantic boundaries
PARAGRAPH_BREAKS = re.compile(r"\n\n+")
CODE_BLOCK = re.compile(r"```[\s\S]*?```")
INLINE_CODE = re.compile(r"`[^`]+`")

# Content-type indicators
CHAT_MARKER = re.compile(r"^\s*(User|Agent|Human|Assistant|系统|用户|助手):", re.M)
LOG_ERROR = re.compile(r"\b(ERROR|FATAL|CRITICAL|Exception|错误|异常)\b", re.I)
LOG_WARN = re.compile(r"\b(WARN|WARNING|警告)\b", re.I)


def _detect_content_type(text: str) -> ContentType:
    """Auto-detect content type from text."""
    if CHAT_MARKER.search(text):
        return ContentType.CHAT
    if ".py" in text[:200] or "def " in text[:200] or "class " in text[:200]:
        return ContentType.CODE
    if ".log" in text[:200] or LOG_ERROR.search(text):
        return ContentType.LOG
    return ContentType.TEXT


def _split_into_paragraphs(text: str) -> list[str]:
    """Split text into paragraphs, preserving code blocks as single units."""
    # Replace code blocks with placeholders so we don't split inside them
    code_blocks: list[str] = []
    for i, match in enumerate(CODE_BLOCK.finditer(text)):
        placeholder = f"\x00CODEBLOCK{i}\x00"
        code_blocks.append(match.group())
        text = text[:match.start()] + placeholder + text[match.end():]

    paragraphs = PARAGRAPH_BREAKS.split(text)
    result: list[str] = []
    for para in paragraphs:
        for i, block in enumerate(code_blocks):
            placeholder = f"\x00CODEBLOCK{i}\x00"
            if placeholder in para:
                para = para.replace(placeholder, block)
        para = para.strip()
        if para:
            result.append(para)
    return result


def _importance_of_paragraph(para: str, ctype: ContentType) -> float:
    """Score 0.0–1.0 how important this paragraph is."""
    score = 0.5  # baseline

    # Boost signals
    if ctype == ContentType.CHAT:
        if re.search(r"(决定|decision|结论|conclusion|结论是|答案是)", para, re.I):
            score += 0.3
        if re.search(r"(问题|question|疑问|issue|求助)", para, re.I):
            score += 0.2
        if re.search(r"(解决|solution|修复|fix|已解决)", para, re.I):
            score += 0.2
        if CHAT_MARKER.search(para):
            score += 0.1

    elif ctype == ContentType.CODE:
        if re.search(r"\b(def |class |import |async |await )\b", para):
            score += 0.3
        if re.search(r"^\s*(if |for |while |return |try |with )", para, re.M):
            score += 0.1
        if INLINE_CODE.search(para):
            score += 0.1

    elif ctype == ContentType.LOG:
        if LOG_ERROR.search(para):
            score = 1.0
        elif LOG_WARN.search(para):
            score += 0.3
        elif re.search(r"\b(SUCCESS|完成|done|started)\b", para, re.I):
            score += 0.2

    elif ctype == ContentType.TEXT:
        first_sentence = para.split("。")[0].split(".")[0]
        if len(first_sentence) > 10:
            score += 0.2
        if re.search(r"\b(重要|关键|核心|必须|应该)\b", para):
            score += 0.2

    # Trim to [0, 1]
    return max(0.0, min(1.0, score))


def _chunk_paragraph(para: str, start: int, max_tokens: int = 1000) -> list[Chunk]:
    """Split one paragraph into chunks of ≤ max_tokens."""
    tokens = estimate_tokens(para)
    if tokens <= max_tokens:
        return [
            Chunk(
                id=str(uuid.uuid4())[:8],
                content=para,
                start_pos=start,
                end_pos=start + len(para),
                tokens=tokens,
                importance=_importance_of_paragraph(para, _detect_content_type(para)),
            )
        ]

    # Split by sentence boundaries
    sentences = re.split(r"(?<=[。！？.!?])\s+", para)
    chunks: list[Chunk] = []
    current: list[str] = []
    current_tokens = 0

    for sent in sentences:
        sent_tokens = estimate_tokens(sent)
        if current_tokens + sent_tokens > max_tokens and current:
            content = "".join(current)
            chunks.append(
                Chunk(
                    id=str(uuid.uuid4())[:8],
                    content=content,
                    start_pos=start,
                    end_pos=start + len(content),
                    tokens=current_tokens,
                    importance=_importance_of_paragraph(content, _detect_content_type(content)),
                )
            )
            start += len(content)
            current = [sent]
            current_tokens = sent_tokens
        else:
            current.append(sent)
            current_tokens += sent_tokens

    if current:
        content = "".join(current)
        chunks.append(
            Chunk(
                id=str(uuid.uuid4())[:8],
                content=content,
                start_pos=start,
                end_pos=start + len(content),
                tokens=current_tokens,
                importance=_importance_of_paragraph(content, _detect_content_type(content)),
            )
        )
    return chunks


def step_chunk(text: str, level: CompressionLevel) -> list[Chunk]:
    """Step 1: split text into semantic chunks."""
    paragraphs = _split_into_paragraphs(text)
    all_chunks: list[Chunk] = []
    cursor = 0
    max_tokens = 1000

    for para in paragraphs:
        cursor = text.find(para, cursor)
        chunks = _chunk_paragraph(para, cursor, max_tokens)
        all_chunks.extend(chunks)
        cursor += len(para)

    return all_chunks


# ---------------------------------------------------------------------------
# Step 2 — Dedupe (simple similarity, no TF-IDF)
# ---------------------------------------------------------------------------

def _jaccard_similarity(a: str, b: str) -> float:
    """Token-level Jaccard similarity between two strings."""
    tokens_a = set(a.lower().split())
    tokens_b = set(b.lower().split())
    if not tokens_a or not tokens_b:
        return 0.0
    intersection = tokens_a & tokens_b
    union = tokens_a | tokens_b
    return len(intersection) / len(union)


def step_dedupe(chunks: list[Chunk], threshold: float = 0.85) -> tuple[list[Chunk], int]:
    """
    Step 2: merge near-identical chunks.
    Returns (deduped_chunks, pair_count).
    """
    deduped: list[Chunk] = []
    pairs_merged = 0
    skip_ids: set[str] = set()

    for chunk in chunks:
        if chunk.id in skip_ids:
            continue

        duplicate_of = None
        for other in deduped:
            if other.id in skip_ids:
                continue
            sim = _jaccard_similarity(chunk.content, other.content)
            if sim >= threshold:
                # Merge into the higher-importance chunk
                if chunk.importance > other.importance:
                    # chunk wins: mark other as duplicate of chunk
                    other.duplicate_of = chunk.id
                    skip_ids.add(other.id)
                    # chunk becomes new representative, add to deduped
                    chunk.duplicate_of = None
                    deduped.append(chunk)
                    duplicate_of = other.id
                else:
                    # other wins: mark chunk as duplicate of other
                    chunk.duplicate_of = other.id
                    skip_ids.add(chunk.id)
                    duplicate_of = other.id
                pairs_merged += 1
                break

        if duplicate_of is None and chunk.id not in skip_ids:
            deduped.append(chunk)

    return deduped, pairs_merged


# ---------------------------------------------------------------------------
# Step 3 — Filter
# ---------------------------------------------------------------------------

DEFAULT_EXPIRY_DAYS = 30


def step_filter(
    chunks: list[Chunk],
    level: CompressionLevel,
    content_type: ContentType,
    expired_chunks: Optional[list[Chunk]] = None,
) -> tuple[list[Chunk], int]:
    """
    Step 3: remove low-value / expired chunks.
    Returns (kept_chunks, filtered_count).
    """
    kept: list[Chunk] = []
    filtered = 0

    # Importance threshold by level
    thresholds = {
        CompressionLevel.LIGHT: 0.0,       # keep everything
        CompressionLevel.MEDIUM: 0.3,
        CompressionLevel.AGGRESSIVE: 0.6,
    }
    importance_threshold = thresholds.get(level, 0.3)

    # Content-specific filters
    if content_type == ContentType.LOG:
        # In logs, keep only ERROR/WARN chunks, then apply importance threshold
        kept_log = [c for c in chunks if LOG_ERROR.search(c.content) or LOG_WARN.search(c.content)]
        # Apply importance threshold even for LOG type (aggressive keeps everything)
        if level != CompressionLevel.LIGHT:
            kept_log = [c for c in kept_log if c.importance >= importance_threshold]
        dropped = len(chunks) - len(kept_log)
        return kept_log, dropped

    for chunk in chunks:
        if chunk.is_expired and level != CompressionLevel.LIGHT:
            filtered += 1
            continue
        if chunk.importance < importance_threshold:
            filtered += 1
            continue
        kept.append(chunk)

    return kept, filtered


# ---------------------------------------------------------------------------
# Step 4 — Distill (LLM placeholder)
# ---------------------------------------------------------------------------

def step_distill(
    chunks: list[Chunk],
    level: CompressionLevel,
    content_type: ContentType,
) -> list[str]:
    """
    Step 4: LLM-powered distillation (placeholder).

    TODO: integrate with LLMQueue for batch summarization.
    Current implementation returns chunks as-is for light/medium
    when no LLM is available.
    """
    if level == CompressionLevel.LIGHT:
        # Light: just strip trailing whitespace
        return [c.content.strip() for c in chunks]

    # Medium / Aggressive: placeholder for LLM distillation
    # In production this would call the LLM to summarize each chunk.
    # For now, drop very low-importance and return the rest.
    result: list[str] = []
    for c in chunks:
        if c.importance < 0.4:
            continue  # skip low-signal content
        result.append(c.content.strip())
    return result


# ---------------------------------------------------------------------------
# Step 5 — Output
# ---------------------------------------------------------------------------

def step_output(
    distilled: list[str],
    level: CompressionLevel,
    content_type: ContentType,
) -> str:
    """Step 5: assemble final compressed text."""
    if not distilled:
        return ""

    if level == CompressionLevel.LIGHT:
        # Remove blank lines only
        lines = []
        for s in distilled:
            lines.extend(s.splitlines())
        # Deduplicate consecutive identical lines
        cleaned: list[str] = []
        prev = None
        for line in lines:
            line = line.strip()
            if line and line != prev:
                cleaned.append(line)
                prev = line
        return "\n".join(cleaned)

    if content_type == ContentType.CHAT:
        return "\n\n".join(distilled)

    if content_type == ContentType.LOG:
        return "\n".join(distilled)

    # Default: paragraph-style joining
    return "\n\n".join(distilled)


# ---------------------------------------------------------------------------
# Main Compressor Class
# ---------------------------------------------------------------------------


class MemoryCompressor:
    """
    5-Step Context Compression Pipeline
    ==================================
    Chunk → Dedupe → Filter → Distill → Output

    Args:
        dedupe_threshold: similarity score above which chunks are merged (default 0.85)
        max_tokens_per_chunk: max tokens per chunk (default 1000)
    """

    def __init__(
        self,
        dedupe_threshold: float = 0.85,
        max_tokens_per_chunk: int = 1000,
    ) -> None:
        self.dedupe_threshold = dedupe_threshold
        self.max_tokens_per_chunk = max_tokens_per_chunk

    def compress(
        self,
        text: str,
        level: str = "medium",
        content_type: str = "auto",
    ) -> CompressResult:
        """
        Compress text through the 5-step pipeline.

        Args:
            text: input text to compress
            level: "light" | "medium" | "aggressive"
            content_type: "auto" | "chat" | "code" | "log" | "text"

        Returns:
            CompressResult with compressed text and metadata
        """
        # Normalise inputs
        comp_level = CompressionLevel(level)
        if content_type == "auto":
            detected = _detect_content_type(text)
            comp_type: ContentType = detected
        else:
            comp_type = ContentType(content_type)

        original_length = len(text)

        # Step 1 — Chunk
        chunks = step_chunk(text, comp_level)
        chunks_count = len(chunks)

        # Step 2 — Dedupe
        chunks, deduped_pairs = step_dedupe(chunks, self.dedupe_threshold)

        # Step 3 — Filter
        chunks, filtered_count = step_filter(chunks, comp_level, comp_type)

        # Step 4 — Distill
        distilled = step_distill(chunks, comp_level, comp_type)

        # Step 5 — Output
        compressed_text = step_output(distilled, comp_level, comp_type)
        compressed_length = len(compressed_text)

        ratio = compressed_length / original_length if original_length > 0 else 0.0

        return CompressResult(
            original_text=text,
            compressed_text=compressed_text,
            original_length=original_length,
            compressed_length=compressed_length,
            compression_ratio=ratio,
            chunks_count=chunks_count,
            deduped_pairs=deduped_pairs,
            filtered_count=filtered_count,
            metadata={
                "level": level,
                "content_type": comp_type.value,
                "distill_count": len(distilled),
            },
        )

    def compress_streaming(
        self,
        text: str,
        level: str = "medium",
        content_type: str = "auto",
        callback: Optional[Callable[[str, dict], None]] = None,
    ) -> Generator[dict, None, None]:
        """
        Stream compression steps as dict events.

        Each yielded dict has: {"step": str, "data": Any}
        """
        comp_level = CompressionLevel(level)
        if content_type == "auto":
            detected = _detect_content_type(text)
            comp_type: ContentType = detected
        else:
            comp_type = ContentType(content_type)

        # Step 1
        chunks = step_chunk(text, comp_level)
        yield {"step": "chunk", "data": {"chunks": len(chunks), "chunk_ids": [c.id for c in chunks]}}
        if callback:
            callback("chunk", {"count": len(chunks)})

        # Step 2
        chunks, pairs = step_dedupe(chunks, self.dedupe_threshold)
        yield {"step": "dedupe", "data": {"pairs_merged": pairs, "remaining": len(chunks)}}
        if callback:
            callback("dedupe", {"pairs": pairs})

        # Step 3
        chunks, filtered = step_filter(chunks, comp_level, comp_type)
        yield {"step": "filter", "data": {"removed": filtered, "remaining": len(chunks)}}
        if callback:
            callback("filter", {"removed": filtered})

        # Step 4
        distilled = step_distill(chunks, comp_level, comp_type)
        yield {"step": "distill", "data": {"lines": len(distilled)}}
        if callback:
            callback("distill", {"lines": len(distilled)})

        # Step 5
        result = step_output(distilled, comp_level, comp_type)
        yield {"step": "output", "data": {"text": result, "length": len(result)}}
        if callback:
            callback("output", {"text": result})

    def analyze_potential(self, text: str) -> dict:
        """
        Analyse compression potential without performing full compression.

        Returns a dict with estimated metrics.
        """
        ctype = _detect_content_type(text)
        paragraphs = _split_into_paragraphs(text)
        total_chars = len(text)
        total_tokens = estimate_tokens(text)
        blank_lines = sum(1 for p in paragraphs if not p.strip())
        code_blocks = len(CODE_BLOCK.findall(text))

        # Estimate compression ratio range by level
        level_estimates = {
            "light": (0.5, 0.7),
            "medium": (0.2, 0.4),
            "aggressive": (0.1, 0.2),
        }
        lo, hi = level_estimates["medium"]

        return {
            "original_length": total_chars,
            "estimated_tokens": total_tokens,
            "paragraphs": len(paragraphs),
            "blank_lines": blank_lines,
            "code_blocks": code_blocks,
            "detected_type": ctype.value,
            "estimated_compression_ratio": {"light": lo, "medium": (lo + hi) / 2, "aggressive": hi},
            "suggested_level": "medium",
        }


# ---------------------------------------------------------------------------
# CLI Entry Point (optional)
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys, json

    compressor = MemoryCompressor()

    if len(sys.argv) < 2:
        print("Usage: python memory_compressor.py <text> [--level light|medium|aggressive] [--type chat|code|log|text]")
        sys.exit(1)

    text = sys.argv[1]
    level = "medium"
    ctype = "auto"

    args = sys.argv[2:]
    for i, arg in enumerate(args):
        if arg == "--level" and i + 1 < len(args):
            level = args[i + 1]
        if arg == "--type" and i + 1 < len(args):
            ctype = args[i + 1]

    result = compressor.compress(text, level=level, content_type=ctype)
    print(json.dumps({
        "original_length": result.original_length,
        "compressed_length": result.compressed_length,
        "compression_ratio": round(result.compression_ratio, 3),
        "chunks_count": result.chunks_count,
        "deduped_pairs": result.deduped_pairs,
        "filtered_count": result.filtered_count,
        "compressed_text": result.compressed_text,
        "metadata": result.metadata,
    }, ensure_ascii=False, indent=2))
