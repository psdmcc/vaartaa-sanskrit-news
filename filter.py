def is_sanskrit_candidate(script_label, register_result):
    label = register_result.get("label")
    scores = register_result.get("scores", {})

    classical_score = scores.get("classical", 0)

    if label == "classical":
        return classical_score > 0.25  # or tune threshold

    if label == "hybrid":
        return classical_score > 0.35

    return False
