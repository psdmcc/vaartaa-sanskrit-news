import re

BRACKET_NOISE = re.compile(r"\[.*?\]|\(.*?\)")
MULTISPACE = re.compile(r"\s+")

def normalize_asr(asr):
    """
    Clean YouTube ASR / captions into script-stable text.
    """

    if not asr:
        return ""

    # 1. If it's not a string (some APIs return lists/dicts)
    if isinstance(asr, dict):
        # try common keys
        asr = asr.get("text") or asr.get("asr") or ""
    elif isinstance(asr, list):
        # yt-dlp sometimes returns event lists
        asr = " ".join(
            seg.get("utf8", "") if isinstance(seg, dict) else str(seg)
            for seg in asr
        )

    asr = str(asr)

    # 2. Remove bracketed noise like [संगीत], [Music], etc.
    asr = BRACKET_NOISE.sub(" ", asr)

    # 3. Remove weird YouTube caption artifacts
    asr = asr.replace("\n", " ")

    # 4. Normalize whitespace
    asr = MULTISPACE.sub(" ", asr).strip()

    return asr
