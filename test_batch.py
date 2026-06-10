from concurrent.futures import ThreadPoolExecutor, as_completed
import time

from src.core.db import (
    get_conn,
    get_video_status,
    mark_done,
    increment_retry
)
from src.ingestion.youtube import fetch_transcript_with_retry


# -----------------------------
# CONFIG
# -----------------------------
MAX_WORKERS = 3   # safe for Intel Mac + yt-dlp


playlist = [
"PgHM8GwvGVQ",
    "C83SbWRHbh8",
    "ZLXNLb5t5QA",
]


# -----------------------------
# PROCESS SINGLE VIDEO
# -----------------------------
def process_video(video_id):
    con = get_conn()

    status = get_video_status(con, video_id)

    if status == "done":
        return ("SKIP", video_id)

    try:
        text = fetch_transcript_with_retry(video_id)

        if not text:
            increment_retry(con, video_id, "NO_TRANSCRIPT")
            return ("FAIL", video_id)

        mark_done(con, video_id, text)
        return ("DONE", video_id)

    except Exception as e:
        increment_retry(con, video_id, str(e))
        return ("ERROR", video_id)


# -----------------------------
# PARALLEL RUNNER
# -----------------------------
def run_batch_parallel():
    print(f"[BATCH START] workers={MAX_WORKERS} videos={len(playlist)}")

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = [executor.submit(process_video, vid) for vid in playlist]

        for f in as_completed(futures):
            status, vid = f.result()
            print(f"[{status}] {vid}")


if __name__ == "__main__":
    run_batch_parallel()
