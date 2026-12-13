"""Chunk length, overlap, and boundary quality profiling."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

_TOKEN = re.compile(r"\w+|[^\w\s]")


def estimate_tokens(text):
    return len(_TOKEN.findall(text or ""))


def _jaccard(a_tokens, b_tokens):
    a_set, b_set = set(a_tokens), set(b_tokens)
    if not a_set or not b_set:
        return 0.0
    return len(a_set & b_set) / len(a_set | b_set)


@dataclass(frozen=True, slots=True)
class ChunkProfile:
    count: int
    token_min: int
    token_max: int
    token_mean: float
    token_p50: float
    token_p95: float
    empty_chunks: int
    mean_overlap_jaccard: float
    mid_sentence_boundaries: int
    oversized_chunks: int

    def to_dict(self):
        return {
            "count": self.count,
            "token_min": self.token_min,
            "token_max": self.token_max,
            "token_mean": round(self.token_mean, 3),
            "token_p50": round(self.token_p50, 3),
            "token_p95": round(self.token_p95, 3),
            "empty_chunks": self.empty_chunks,
            "mean_overlap_jaccard": round(self.mean_overlap_jaccard, 4),
            "mid_sentence_boundaries": self.mid_sentence_boundaries,
            "oversized_chunks": self.oversized_chunks,
        }


def _percentile(values, pct):
    if not values:
        return 0.0
    ordered = sorted(values)
    rank = (pct / 100) * (len(ordered) - 1)
    low = math.floor(rank)
    high = math.ceil(rank)
    if low == high:
        return float(ordered[int(rank)])
    return float(ordered[low] + (ordered[high] - ordered[low]) * (rank - low))


def profile_chunks(chunks, max_tokens=None):
    texts = [str(c.get("text", c)) if isinstance(c, dict) else str(c) for c in chunks]
    counts = [estimate_tokens(text) for text in texts]
    overlaps = []
    mid_sentence = 0
    for previous, current in zip(texts, texts[1:], strict=False):
        overlaps.append(_jaccard(_TOKEN.findall(previous.lower()), _TOKEN.findall(current.lower())))
        stripped = previous.rstrip()
        if stripped and stripped[-1] not in ".!?:;)\"']" and not stripped.endswith("```"):
            mid_sentence += 1
    oversized = sum(1 for count in counts if max_tokens is not None and count > max_tokens)
    return ChunkProfile(
        count=len(texts),
        token_min=min(counts) if counts else 0,
        token_max=max(counts) if counts else 0,
        token_mean=(sum(counts) / len(counts) if counts else 0.0),
        token_p50=_percentile(counts, 50),
        token_p95=_percentile(counts, 95),
        empty_chunks=sum(1 for text in texts if not text.strip()),
        mean_overlap_jaccard=(sum(overlaps) / len(overlaps) if overlaps else 0.0),
        mid_sentence_boundaries=mid_sentence,
        oversized_chunks=oversized,
    )
