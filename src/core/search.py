import numpy as np
from src.analysis.embeddings import embed_text
from src.core.vector_index import VectorIndex

INDEX = VectorIndex()


def init_index():
    INDEX.build()


def search(query, top_k=10):
    qvec = embed_text(query)

    results = INDEX.search(qvec, top_k)

    return [
        {"video_id": vid, "score": score}
        for vid, score in results
    ]
