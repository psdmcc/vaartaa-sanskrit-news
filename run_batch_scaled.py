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
BASE_DELAY = (2.5, 5.0)


# -----------------------------
# LOAD DATA
# -----------------------------
df = pd.read_csv(INPUT_CSV)
ALL_VIDEOS = df["video_id"].dropna().tolist()


# -----------------------------
# BUILD QUEUE (RESUME SAFE)
# -----------------------------
def build_queue(videos):
    queue = []
    for vid in videos:
        outpath = OUTDIR / f"{vid}.txt"
        if not outpath.exists():
            queue.append(vid)
    return queue


# -----------------------------
# FETCH WITH RETRY + BACKOFF
# -----------------------------
def safe_fetch(vid):
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            time.sleep(random.uniform(*BASE_DELAY))
            return fetch_transcript(vid)
        except Exception as e:
            print(f"[RETRY {attempt}/{MAX_RETRIES}] {vid} → {e}")
            time.sleep((2 ** attempt) + random.random() * 2)
    return None


# -----------------------------
# PROCESSOR
# -----------------------------
def process(queue):
    success = 0
    failed = 0

    for vid in tqdm(queue, desc="Processing queue"):

        data = safe_fetch(vid)

        if not data or "asr_hi" not in data:
            print(f"[FAIL] {vid}")
            failed += 1
            continue

        text = data["asr_hi"].strip()

        if not text:
            print(f"[FAIL EMPTY] {vid}")
            failed += 1
            continue

        outpath = OUTDIR / f"{vid}.txt"
        outpath.write_text(text, encoding="utf-8")

        print(f"[OK] {vid} tokens={len(text.split())}")
        success += 1

    print("\n--- SUMMARY ---")
    print("Success:", success)
    print("Failed:", failed)


# -----------------------------
# ENTRY
# -----------------------------
if __name__ == "__main__":
    queue = build_queue(ALL_VIDEOS)

    print(f"Total videos: {len(ALL_VIDEOS)}")
    print(f"Remaining queue: {len(queue)}")

    process(queue)
