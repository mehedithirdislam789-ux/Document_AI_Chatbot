from functools import lru_cache

from backend.core.config import EMBEDDING_MODEL


@lru_cache(maxsize=1)
def model():

    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(
        EMBEDDING_MODEL,
        device="cpu"
    )


def embed(texts, query=False):

    prefix = "query: " if query else "passage: "

    return model().encode(
        [prefix + text for text in texts],
        batch_size=8,
        normalize_embeddings=True,
        show_progress_bar=False
    ).tolist()