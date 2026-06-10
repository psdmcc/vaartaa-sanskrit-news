from pathlib import Path
import pandas as pd
import time
import random
import threading
from queue import Queue
from tqdm import tqdm

from src.ingest.youtube import fetch_transcript


# -----------------------------
# CONFIG
# -----------------------------
INPUT_CSV = "data/test_scrape.csv"
OUTDIR = Path("data/transcripts")
OUTDIR.mkdir(parents=True, exist_ok=True)

NUM_WORKERS = 3          # SAFE: 2–4 max
MAX_RETRIES = 3

# global rate limiter (VERY IMPORTANT)
GLOBAL_MIN_DELAY = 2.5
GLOBAL_MAX_DELAY = 5.0

lock = threading.Lock()
last_request_time = 0


# -----------------------------
# GLOBAL RATE LIMITER
# -----------------------------
def throttle():
    global last_request_time

    with lock:
        now = time.time()
        wait_time = random.uniform(GLOBAL_MIN_DELAY, GLOBAL_MAX_DELAY)

        delta = now - last_request_time
        if delta < wait_time:
            time.sleep(wait_time - delta)

        last_request_time = time.time()


# -----------------------------
# SAFE FETCH
# -----------------------------
def safe_fetch(vid):
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            throttle()
            return fetch_transcript(vid)

        except Exception as e:
            print(f"[RETRY {attempt}] {vid} → {e}")
            time.sleep((2 ** attempt) + random.random() * 2)

    return None


# -----------------------------
# WORKER
# -----------------------------
def worker(queue, progress):
    while True:
        vid = queue.get()
        if vid is None:
            break

        try:
            outpath = OUTDIR / f"{vid}.txt"

            if outpath.exists():
                progress.update(1)
                queue.task_done()
                continue

            data = safe_fetch(vid)

            if not data or "asr_hi" not in data:
                print(f"[FAIL] {vid}")
                progress.update(1)
                queue.task_done()
                continue

            text = data["asr_hi"].strip()

            if not text:
                print(f"[EMPTY] {vid}")
                progress.update(1)
                queue.task_done()
                continue

            outpath.write_text(text, encoding="utf-8")
            print(f"[OK] {vid} tokens={len(text.split())}")

        except Exception as e:
            print(f"[ERROR] {vid} → {e}")

        finally:
            progress.update(1)
            queue.task_done()


# -----------------------------
# MAIN
# -----------------------------
def main():
    df = pd.read_csv(INPUT_CSV)
    videos = df["video_id"].dropna().tolist()

    queue = Queue()
    progress = tqdm(total=len(videos), desc="Processing")

    # enqueue
    for vid in videos:
        queue.put(vid)

    # start workers
    threads = []
    for _ in range(NUM_WORKERS):
        t = threading.Thread(target=worker, args=(queue, progress))
        t.start()
        threads.append(t)

    # stop signals
    for _ in range(NUM_WORKERS):
        queue.put(None)

    for t in threads:
        t.join()

    progress.close()
    print("\nDONE")


if __name__ == "__main__":
    main()
