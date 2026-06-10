import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from src.core.db import get_conn
from src.ingestion.youtube import fetch_transcript_with_retry


def get_pending(limit=100):
    con = get_conn()
    return con.execute("""
        SELECT video_id
        FROM videos
        WHERE status = 'pending'
        LIMIT ?
    """, (limit,)).fetchall()


def mark_done(video_id, transcript):
    con = get_conn()
    con.execute("""
        UPDATE videos
        SET transcript = ?, status = 'done'
        WHERE video_id = ?
    """, (transcript, video_id))
    con.commit()


def mark_failed(video_id, error="FAILED"):
    con = get_conn()
    con.execute("""
        UPDATE videos
        SET status = 'failed', last_error = ?
        WHERE video_id = ?
    """, (error, video_id))
    con.commit()


def process(video_id):
    try:
        text = fetch_transcript_with_retry(video_id)

        if not text:
            mark_failed(video_id, "NO_TRANSCRIPT")
            print(f"[FAIL] {video_id}")
            return

        mark_done(video_id, text)
        print(f"[DONE] {video_id}")

    except Exception as e:
        mark_failed(video_id, str(e))
        print(f"[ERROR] {video_id}: {e}")


def run_batch(workers=3, limit=100):
    videos = [v[0] for v in get_pending(limit)]

    print(f"[BATCH START] workers={workers} videos={len(videos)}")

    with ThreadPoolExecutor(max_workers=workers) as ex:
        futures = [ex.submit(process, v) for v in videos]

        for f in as_completed(futures):
            _ = f.result()


if __name__ == "__main__":
    run_batch(workers=3, limit=200)
