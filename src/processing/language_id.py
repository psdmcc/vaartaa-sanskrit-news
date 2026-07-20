"""
Lightweight heuristic language identification for Indic transcripts.

Returns one of:
    - sanskrit
    - hindi
    - mixed
    - non-devanagari
    - unknown

This module intentionally uses simple heuristics. It is designed as a
fast first-pass filter before downstream corpus processing.
"""

from __future__ import annotations

import re

DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")

HINDI_MARKERS = (
    "है",
    "हैं",
    "था",
    "और",
    "लेकिन",
)

SANSKRIT_MARKERS = (
    "अस्ति",
    "च",
    "यत्",
    "तत्",
    "इति",
)


def classify_language(text: str) -> str:
    """
    Classify a text using lightweight lexical heuristics.

    Parameters
    ----------
    text
        Input text.

    Returns
    -------
    str
        One of:
            "sanskrit"
            "hindi"
            "mixed"
            "non-devanagari"
            "unknown"
    """

    if not text:
        return "unknown"

    text = str(text)

    devanagari_chars = len(DEVANAGARI_RE.findall(text))
    dev_ratio = devanagari_chars / max(len(text), 1)

    hindi_hits = sum(marker in text for marker in HINDI_MARKERS)
    sanskrit_hits = sum(marker in text for marker in SANSKRIT_MARKERS)

    if dev_ratio < 0.20:
        return "non-devanagari"

    if hindi_hits > sanskrit_hits + 1:
        return "hindi"

    if sanskrit_hits > hindi_hits + 1:
        return "sanskrit"

    if dev_ratio > 0.60:
        return "sanskrit"

    return "mixed"