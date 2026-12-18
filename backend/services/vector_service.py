from functools import lru_cache

from backend.core.config import VECTOR_DB_DIR
from backend.services.embedding_service import embed


@lru_cache(maxsize=1)
def collection():

    import chromadb

    client = chromadb.PersistentClient(
        path=str(VECTOR_DB_DIR)
    )

    return client.get_or_create_collection(
        "documents",
        metadata={"hnsw:space": "cosine"}
    )


def index_document(doc_id, chunks):

    for start in range(0, len(chunks), 32):

        batch = chunks[start:start + 32]

        texts = [
            chunk["text"]
            for chunk in batch
        ]

        collection().upsert(
            ids=[
                f"{doc_id}:{start + i}"
                for i in range(len(batch))
            ],
            documents=texts,
            embeddings=embed(texts),
            metadatas=[
                {
                    "document_id": doc_id,
                    "page": chunk["page"]
                }
                for chunk in batch
            ]
        )


def delete_document(doc_id):

    collection().delete(
        where={"document_id": doc_id}
    )


def retrieve(question, ids):

    if not ids or not collection().count():
        return []

    result = collection().query(
        query_embeddings=embed([question], query=True),
        n_results=min(5, collection().count()),
        where={
            "document_id": {
                "$in": ids
            }
        }
    )

    return [
        {
            "id": chunk_id,
            "text": text,
            **metadata,
            "distance": distance
        }
        for chunk_id, text, metadata, distance in zip(
            result["ids"][0],
            result["documents"][0],
            result["metadatas"][0],
            result["distances"][0]
        )
        if distance <= 0.45
    ]