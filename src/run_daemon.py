import time
import random

from src.core.db import init_db, fetch_pending
from src.core.worker import process_video


# -----------------------------
# CONFIG
# -----------------------------
WORKER_SLEEP_EMPTY = 10        # when no jobs exist
WORKER_BATCH_SIZE = 1000       # how many to load per cycle
CYCLE_SLEEP = 2                # small pause between cycles


# -----------------------------
# DAEMON LOOP
# -----------------------------
def run_daemon():
    con = init_db()

    print("\n🚀 Corpus Daemon Started\n")

    while True:

        # -------------------------
        # LOAD JOBS (pending + retry)
        # -------------------------
        jobs = fetch_pending(con, limit=WORKER_BATCH_SIZE)

        if not jobs:
            print("[IDLE] No jobs. Sleeping...")
            time.sleep(WORKER_SLEEP_EMPTY)
            continue

        print(f"[CYCLE] Processing {len(jobs)} jobs")

        processed = 0
        failed = 0

        for (vid,) in jobs:

            try:
                process_video(con, vid)
                processed += 1

            except Exception as e:
                # hard safety net (should rarely trigger)
                print(f"[DAEMON FAIL SAFE] {vid} → {e}")
                failed += 1

            # global pacing between jobs (CRITICAL for 429 stability)
            time.sleep(random.uniform(2.5, 5.0))

        print(f"[CYCLE DONE] success={processed} failed={failed}")

        # small cooldown between DB cycles
        time.sleep(CYCLE_SLEEP)


# -----------------------------
# ENTRY
# -----------------------------
if __name__ == "__main__":
    run_daemon()
