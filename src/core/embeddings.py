from sentence_transformers import SentenceTransformer

# CPU-safe model for macOS Intel
_model = SentenceTransformer("all-MiniLM-L6-v2")


def embed(text: str):
    """
    Returns embedding vector (list[float])
    """
    if not text or not isinstance(text, str):
        return None

    return _model.encode(text).tolist()
