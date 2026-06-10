# =========================
# Sanskrit Register Model
# =========================

from collections import Counter


# -------------------------
# BASIC FEATURES
# -------------------------

def tokenise(text):
    if isinstance(text, list):
        text = " ".join(str(x) for x in text)

    if not isinstance(text, str):
        text = str(text)

    return text.split()


def count_devanagari(text):
    return sum(1 for c in text if "\u0900" <= c <= "\u097F")


def avg_token_length(tokens):
    if not tokens:
        return 0
    return sum(len(t) for t in tokens) / len(tokens)


def compound_proxy(tokens):
    return sum(1 for t in tokens if len(t) > 10 or "-" in t)


def latin_tokens(tokens):
    return sum(1 for t in tokens if t.isascii() and t.isalpha())


def rare_token_ratio(tokens):
    if not tokens:
        return 0
    freq = Counter(tokens)
    return sum(1 for t in tokens if freq[t] == 1) / len(tokens)


def sentence_proxy(text):
    return text.count(".") + text.count("।") + text.count("?")


# -------------------------
# FEATURE ENGINE
# -------------------------

def extract_features(text):
    tokens = tokenise(text)
    total_chars = len(text) or 1

    MCI = (
        compound_proxy(tokens) / max(len(tokens), 1)
        + avg_token_length(tokens) / 12
        + rare_token_ratio(tokens)
        + count_devanagari(text) / total_chars
    ) / 4

    SCI = 1 - min(len(tokens) / 300, 1)
    LMI = latin_tokens(tokens) / max(len(tokens), 1)
    SPI = count_devanagari(text) / total_chars
    DFI = min(sentence_proxy(text) / 10, 1)
    CSI = latin_tokens(tokens) / max(len(tokens), 1)

    return {
        "MCI": MCI,
        "SCI": SCI,
        "LMI": LMI,
        "SPI": SPI,
        "DFI": DFI,
        "CSI": CSI
    }


# -------------------------
# REGISTER MODEL
# -------------------------

def compute_registers(f):
    classical = (
        0.35 * f["MCI"] +
        0.20 * f["SPI"] +
        0.15 * f["DFI"] -
        0.15 * f["LMI"] -
        0.15 * f["CSI"]
    )

    broadcast = (
        0.40 * f["SCI"] +
        0.25 * f["DFI"] +
        0.15 * f["SPI"] -
        0.10 * f["MCI"] -
        0.10 * f["CSI"]
    )

    hybrid = (
        0.35 * f["CSI"] +
        0.25 * f["LMI"] +
        0.20 * f["SCI"] -
        0.10 * f["SPI"] -
        0.10 * f["MCI"]
    )

    scores = {
        "classical": classical,
        "broadcast": broadcast,
        "hybrid": hybrid
    }

    label = max(scores, key=scores.get)

    return label, scores


# -------------------------
# MAIN FUNCTION
# -------------------------

def analyse_register(text):
    features = extract_features(text)
    label, scores = compute_registers(features)

    return {
        "label": label,
        "scores": scores,
        "features": features
    }
