import numpy as np

# SentenceTransformer import is kept minimal and safe
from sentence_transformers import SentenceTransformer


# Use a SMALL, stable, CPU-friendly model
# (avoids heavy torch / transformer edge cases)
MODEL_NAME = "all-MiniLM-L6-v2"

MODEL = None


def _load_model():
    """
    Lazy-load model so embeddings scripts don't fail at import time
    if transformers/torch are partially misconfigured.
    """
    global MODEL
    if MODEL is None:
        MODEL = SentenceTransformer(MODEL_NAME, device="cpu")
    return MODEL


def embed_text(text: str):
    """
    Convert text → embedding vector (stable CPU path).
    Returns np.float32 vector or None.
    """
    if not text or not isinstance(text, str):
        return None

    model = _load_model()

    # encode safely on CPU
    vec = model.encode(
        text,
        show_progress_bar=False,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    return np.asarray(vec, dtype=np.float32)


def embed_batch(texts):
    """
    Optional helper for future scaling (batch encoding).
    """
    texts = [t for t in texts if isinstance(t, str) and t.strip()]
    if not texts:
        return []

    model = _load_model()

    vecs = model.encode(
        texts,
        show_progress_bar=False,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    return np.asarray(vecs, dtype=np.float32)
