from fastapi import APIRouter
from src.core.db import get_conn

router = APIRouter()


@router.get("/stats")
def stats():
    con = get_conn()

    status = con.execute("""
        SELECT status, COUNT(*)
        FROM videos
        GROUP BY status
    """).fetchall()

    failed = con.execute("""
        SELECT video_id, last_error, retries
        FROM videos
        WHERE status='failed'
        ORDER BY retries DESC
        LIMIT 20
    """).fetchall()

    clusters = con.execute("""
        SELECT cluster_id, COUNT(*)
        FROM videos
        WHERE cluster_id IS NOT NULL
        GROUP BY cluster_id
    """).fetchall()

    return {
        "status": status,
        "failed": failed,
        "clusters": clusters
    }
