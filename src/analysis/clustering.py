import numpy as np
import pandas as pd

from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from src.core.db import init_db, load_embeddings


# -----------------------------
# LOAD EMBEDDINGS
# -----------------------------
def load_matrix():
    con = init_db()
    data = load_embeddings(con)

    vids = []
    vecs = []

    for vid, vec in data:
        vids.append(vid)
        vecs.append(vec)

    return vids, np.array(vecs)


# -----------------------------
# CLUSTERING
# -----------------------------
def cluster_embeddings(vecs, n_clusters=6):
    model = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = model.fit_predict(vecs)
    return labels


# -----------------------------
# DIMENSION REDUCTION (UMAP)
# -----------------------------
def reduce_dimensions(vecs):
    pca = PCA(n_components=2)
    return pca.fit_transform(vecs)
    return reducer.fit_transform(vecs)


# -----------------------------
# MAIN PIPELINE
# -----------------------------
def run():
    vids, vecs = load_matrix()

    if len(vecs) == 0:
        print("No embeddings found")
        return

    labels = cluster_embeddings(vecs, n_clusters=6)
    coords = reduce_dimensions(vecs)

    df = pd.DataFrame({
        "video_id": vids,
        "x": coords[:, 0],
        "y": coords[:, 1],
        "cluster": labels
    })

    df.to_csv("data/discourse_map.csv", index=False)

    print("Saved → data/discourse_map.csv")


if __name__ == "__main__":
    run()
