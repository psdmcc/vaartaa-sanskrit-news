def is_sanskrit_candidate(script_label, register_result):
    label = register_result.get("label")

    # allow classical regardless of script, but weight confidence
    if label == "classical":
        return script_label in ["deva-heavy", "mixed", "non-deva"]

    # hybrid needs at least some Devanagari signal
    if label == "hybrid":
        return script_label in ["deva-heavy", "mixed"]

    return False
