import re


HINDI_FUNCTION_WORDS = {
    "है", "था", "थे", "हैं", "कि", "लेकिन", "और", "या", "को", "से", "में"
}

SANSKRIT_MARKERS = {
    "इति", "च", "तु", "एव", "अथ", "यत्", "हि", "वा", "न", "स", "एष"
}


def _tokenize(text):
    return text.split()


def sandhi_proxy(text: str) -> float:
    """
    crude proxy:
    longer Devanagari tokens often indicate Sanskrit compounds
    """
    tokens = _tokenize(text)
    if not tokens:
        return 0.0

    long_tokens = sum(1 for t in tokens if len(t) >= 8)
    return long_tokens / len(tokens)


def hindi_penalty(text: str) -> float:
    tokens = _tokenize(text)
    if not tokens:
        return 0.0

    hits = sum(1 for t in tokens if t in HINDI_FUNCTION_WORDS)
    return hits / len(tokens)


def sanskrit_bonus(text: str) -> float:
    tokens = _tokenize(text)
    if not tokens:
        return 0.0

    hits = sum(1 for t in tokens if t in SANSKRIT_MARKERS)
    return hits / len(tokens)


def sanskrit_score(text: str) -> float:
    """
    final heuristic score:
    higher = more Sanskrit-like
    """

    if not text:
        return 0.0

    sandhi = sandhi_proxy(text)
    hindi_pen = hindi_penalty(text)
    sanskrit_boost = sanskrit_bonus(text)

    score = (1.5 * sandhi) + (1.2 * sanskrit_boost) - (1.5 * hindi_pen)

    return score


def classify_sanskrit(text: str) -> dict:
    score = sanskrit_score(text)

    if score > 0.25:
        label = "sanskrit-dominant"
    elif score > 0.05:
        label = "mixed-sanskrit-hindi"
    else:
        label = "non-sanskrit"

    return {
        "label": label,
        "score": score
    }
