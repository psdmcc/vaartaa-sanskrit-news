def classify_register(row):

    dev = row.get("devanagari_ratio", 0)
    comp = row.get("compound_proxy", 0)
    views = row.get("views", 0) or 0

    if dev > 0.8 and comp > 20:
        return "classicalized_sanskrit"

    if dev > 0.5 and comp < 20:
        return "broadcast_sanskrit"

    if dev < 0.5:
        return "hybrid_code_switched"

    return "unknown"
