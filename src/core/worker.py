import time
import random
from pathlib import Path

from src.ingest.youtube import fetch_transcript
from src.core.db import mark_done, mark_failed, mark_processing


OUTDIR = Path("data/transcripts")
OUTDIR.mkdir(parents=True, exist_ok=True)


def safe_fetch(vid, retries=3):
    for i in range(retries):
        try:
            time.sleep(2.5 + random.random() * 2)
            return fetch_transcript(vid)
        except Exception as e:
            time.sleep((2 ** i) + random.random() * 2)
            last_error = e
    raise last_error


def process_video(con, vid):
    try:
        mark_processing(con, vid)

        data = safe_fetch(vid)

        if not data or "asr_hi" not in data:
            raise Exception("missing transcript")

        text = data["asr_hi"].strip()

        if not text:
            raise Exception("empty transcript")

        outpath = OUTDIR / f"{vid}.txt"
        outpath.write_text(text, encoding="utf-8")

        mark_done(con, vid)

        print(f"[OK] {vid} tokens={len(text.split())}")

    except Exception as e:
        mark_failed(con, vid, e)
        print(f"[FAIL] {vid} → {e}")
