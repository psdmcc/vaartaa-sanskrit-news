from pathlib import Path
import pandas as pd
from tqdm import tqdm
import time
import random

from src.ingest.youtube import fetch_transcript


# -----------------------------
# CONFIG
# -----------------------------
INPUT_CSV = "data/test_scrape.csv"
OUTDIR = Path("data/transcripts")
OUTDIR.mkdir(parents=True, exist_ok=True)

MAX_RETRIES = 3


# -----------------------------
# LOAD DATA
# -----------------------------
df = pd.read_csv(INPUT_CSV)
videos = df["video_id"].dropna().tolist()


# -----------------------------
# CORE BATCH RUNNER
# -----------------------------
def run(videos):
    success = 0
    failed = 0
    skipped = 0

    for vid in tqdm(videos, desc="Processing videos"):

        outpath = OUTDIR / f"{vid}.txt"

        # -------------------------
        # RESUME SUPPORT
        # -------------------------
        if outpath.exists():
            skipped += 1
            continue

        data = None

        # -------------------------
        # RETRY LOOP (CRITICAL FIX FOR 429)
        # -------------------------
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                # jitter BEFORE request reduces burst patterns
                time.sleep(random.uniform(2.5, 5.0))

                data = fetch_transcript(vid)
                break

            except Exception as e:
                print(f"[RETRY {attempt}/{MAX_RETRIES}] {vid} → {e}")

                # exponential backoff + jitter
                time.sleep((2 ** attempt) + random.random() * 2)

                data = None

        # -------------------------
        # FINAL FAILURE CHECK
        # -------------------------
        if not data:
            print(f"[FAIL] transcript fetch failed → {vid}")
            failed += 1
            continue

        if "asr_hi" not in data:
            print(f"[FAIL] missing asr_hi → {vid}")
            failed += 1
            continue

        text = data["asr_hi"].strip()

        if not text:
            print(f"[FAIL] empty transcript → {vid}")
            failed += 1
            continue

        # -------------------------
        # WRITE OUTPUT
        # -------------------------
        outpath.write_text(text, encoding="utf-8")

        print(f"[OK] saved {vid} tokens={len(text.split())}")
        success += 1

    # -----------------------------
    # SUMMARY
    # -----------------------------
    print("\n--- SUMMARY ---")
    print("Success:", success)
    print("Skipped:", skipped)
    print("Failed:", failed)


# -----------------------------
# ENTRY POINT
# -----------------------------
if __name__ == "__main__":
    run(videos)
