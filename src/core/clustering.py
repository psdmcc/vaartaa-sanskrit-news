import numpy as np
from sklearn.cluster import KMeans
from src.core.db import get_conn


def load_embeddings():
    con = get_conn()

    rows = con.execute("""
        SELECT video_id, embedding
        FROM videos
        WHERE embedding IS NOT NULL
    """).fetchall()

    video_ids = []
    vectors = []

    for vid, emb in rows:
        if not emb:
            continue

        try:
            vectors.append(np.array(emb))
            video_ids.append(vid)
        except Exception:
            continue

    return video_ids, np.array(vectors)


def run_clustering(k=8):
    video_ids, X = load_embeddings()

    if len(video_ids) < k:
        print(f"[CLUSTER] not enough data: {len(video_ids)} videos")
        return

    model = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = model.fit_predict(X)

    con = get_conn()

    for vid, cid in zip(video_ids, labels):
        con.execute("""
            UPDATE videos
            SET cluster_id = ?
            WHERE video_id = ?
        """, (int(cid), vid))

    con.commit()

    print(f"[CLUSTER] assigned {len(video_ids)} videos into {k} clusters")
