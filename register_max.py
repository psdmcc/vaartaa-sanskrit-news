import math
from collections import Counter


# -----------------------------
# BASIC LINGUISTIC FEATURES
# -----------------------------

def count_devanagari(text):
    return sum(1 for c in text if "\u0900" <= c <= "\u097F")


def tokenise(text):
    return text.split()


def avg_token_length(tokens):
    if not tokens:
        return 0
    return sum(len(t) for t in tokens) / len(tokens)


def compound_proxy(tokens):
    # heuristic: long tokens or hyphenated strings
    return sum(1 for t in tokens if len(t) > 10 or "-" in t)


def sentence_proxy(text):
    # crude sentence segmentation
    return text.count(".") + text.count("।") + text.count("?")


def latin_tokens(tokens):
    return sum(1 for t in tokens if any(c.isascii() and c.isalpha() for c in t))


def transliteration_proxy(tokens):
    # heuristic: Latin script words in Sanskrit context
    return latin_tokens(tokens)


def rare_token_ratio(tokens):
    # crude proxy: hapax-like approximation
    freq = Counter(tokens)
    if not tokens:
        return 0
    return sum(1 for t in tokens if freq[t] == 1) / len(tokens)


# -----------------------------
# NORMALISATION (simple bounded scaling)
# -----------------------------

def clamp01(x):
    return max(0.0, min(1.0, x))


# -----------------------------
# FEATURE ENGINE
# -----------------------------

def extract_features(text):
    tokens = tokenise(text)

    devanagari = count_devanagari(text)
    total_chars = len(text) or 1

    mci = (
        0.35 * clamp01(compound_proxy(tokens) / max(len(tokens), 1)) +
        0.25 * clamp01(avg_token_length(tokens) / 12) +
        0.20 * clamp01(rare_token_ratio(tokens)) +
        0.20 * clamp01(devanagari / total_chars)
    )

    sci = 1 - clamp01(len(tokens) / 300)  # compression proxy

    lmi = (
        0.4 * clamp01(transliteration_proxy(tokens) / max(len(tokens), 1)) +
        0.3 * clamp01(transliteration_proxy(tokens) / max(len(tokens), 1)) +
        0.3 * clamp01(transliteration_proxy(tokens) / max(len(tokens), 1))
    )

    spi = clamp01(devanagari / total_chars)

    dfi = clamp01(sentence_proxy(text) / 10)

    csi = clamp01(latin_tokens(tokens) / max(len(tokens), 1))

    return {
        "MCI": mci,
        "SCI": sci,
        "LMI": lmi,
        "SPI": spi,
        "DFI": dfi,
        "CSI": csi
    }


# -----------------------------
# REGISTER SCORES
# -----------------------------

def compute_registers(features):
    MCI = features["MCI"]
    SCI = features["SCI"]
    LMI = features["LMI"]
    SPI = features["SPI"]
    DFI = features["DFI"]
    CSI = features["CSI"]

    classical = (
        0.35 * MCI +
        0.20 * SPI +
        0.15 * DFI -
        0.15 * LMI -
        0.15 * CSI
    )

    broadcast = (
        0.40 * SCI +
        0.25 * DFI +
        0.15 * SPI -
        0.10 * MCI -
        0.10 * CSI
    )

    hybrid = (
        0.35 * CSI +
        0.25 * LMI +
        0.20 * SCI -
        0.10 * SPI -
        0.10 * MCI
    )

    scores = {
        "classical": classical,
        "broadcast": broadcast,
        "hybrid": hybrid
    }

    label = max(scores, key=scores.get)

    return label, scores


# -----------------------------
# MAIN ENTRY
# -----------------------------

def analyse_register(text):
    features = extract_features(text)
    label, scores = compute_registers(features)

    return {
        "label": label,
        "scores": scores,
        "features": features
    }
