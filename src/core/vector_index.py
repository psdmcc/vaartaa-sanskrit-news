import numpy as np
from src.core.db import fetch_all


class VectorIndex:
    def __init__(self):
        self.vectors = None
        self.ids = []

    def build(self):
        rows = fetch_all()

        self.ids = []
        vectors = []

        for r in rows:
            vid = r[0]
            emb = r[2]   # IMPORTANT: embedding column

            if emb is None:
                continue

            self.ids.append(vid)
            vectors.append(np.array(emb, dtype=np.float32))

        if len(vectors) == 0:
            self.vectors = np.zeros((0, 0))
            return

        self.vectors = np.vstack(vectors)

        norms = np.linalg.norm(self.vectors, axis=1, keepdims=True)
        self.vectors = self.vectors / np.clip(norms, 1e-8, None)

    def search(self, query_vec, top_k=10):
        q = np.array(query_vec, dtype=np.float32)

        q = q / (np.linalg.norm(q) + 1e-8)

        scores = np.dot(self.vectors, q)

        idxs = np.argsort(-scores)[:top_k]

        return [(self.ids[i], float(scores[i])) for i in idxs]
