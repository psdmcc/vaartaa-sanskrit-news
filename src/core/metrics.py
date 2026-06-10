from src.core.db import get_conn


def get_stats():
    con = get_conn()

    status_counts = con.execute("""
        SELECT status, COUNT(*)
        FROM videos
        GROUP BY status
    """).fetchall()

    failed_samples = con.execute("""
        SELECT video_id, last_error, retries
        FROM videos
        WHERE status = 'failed'
        LIMIT 10
    """).fetchall()

    recent_done = con.execute("""
        SELECT video_id
        FROM videos
        WHERE status = 'done'
        ORDER BY rowid DESC
        LIMIT 10
    """).fetchall()

    cluster_stats = con.execute("""
        SELECT cluster_id, COUNT(*)
        FROM videos
        WHERE cluster_id IS NOT NULL
        GROUP BY cluster_id
    """).fetchall()

    return {
        "status_counts": status_counts,
        "failed_samples": failed_samples,
        "recent_done": recent_done,
        "cluster_stats": cluster_stats
    }
