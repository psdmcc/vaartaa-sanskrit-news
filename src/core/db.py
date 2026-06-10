import duckdb
import os

DB_PATH = "data/corpus.db"


def get_conn():
    os.makedirs("data", exist_ok=True)
    return duckdb.connect(DB_PATH)


def init_db():
    con = get_conn()

    con.execute("""
    CREATE TABLE IF NOT EXISTS videos (
        video_id TEXT PRIMARY KEY,
        transcript TEXT,
        embedding FLOAT[],
        status TEXT DEFAULT 'pending',
        retries INTEGER DEFAULT 0,
        last_error TEXT
    )
    """)

    con.close()


# -----------------------------
# SAFE UPSERT HELPERS
# -----------------------------
def get_video_status(con, video_id):
    row = con.execute(
        "SELECT status FROM videos WHERE video_id = ?",
        [video_id]
    ).fetchone()

    return row[0] if row else None


def upsert_video(con, video_id, transcript=None, status="pending", error=None):
    con.execute("""
    INSERT INTO videos (video_id, transcript, status, retries, last_error)
    VALUES (?, ?, ?, 0, ?)
    ON CONFLICT(video_id) DO UPDATE SET
        transcript = COALESCE(EXCLUDED.transcript, videos.transcript),
        status = EXCLUDED.status,
        last_error = EXCLUDED.last_error
    """, [video_id, transcript, status, error])


def increment_retry(con, video_id, error):
    con.execute("""
    UPDATE videos
    SET retries = retries + 1,
        last_error = ?
    WHERE video_id = ?
    """, [error, video_id])


def mark_done(con, video_id, transcript):
    con.execute("""
    UPDATE videos
    SET transcript = ?,
        status = 'done',
        last_error = NULL
    WHERE video_id = ?
    """, [transcript, video_id])
