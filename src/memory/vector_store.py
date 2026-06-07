import uuid

from src.config import MEMORY_DIR


_collection = None
_embedder = None


def _get_collection():
    global _collection
    if _collection is None:
        import chromadb

        MEMORY_DIR.mkdir(parents=True, exist_ok=True)
        client = chromadb.PersistentClient(path=str(MEMORY_DIR))
        _collection = client.get_or_create_collection(name="research_memory")
    return _collection


def _get_embedder():
    global _embedder
    if _embedder is None:
        from langchain_community.embeddings import SentenceTransformerEmbeddings

        _embedder = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
    return _embedder


def save_to_memory(text: str, metadata: dict) -> None:
    if not text.strip():
        return
    try:
        embedding = _get_embedder().embed_query(text)
        _get_collection().add(
            embeddings=[embedding],
            documents=[text],
            metadatas=[metadata],
            ids=[str(uuid.uuid4())],
        )
    except Exception:
        return


def search_memory(query: str, n_results: int = 3) -> list[str]:
    if not query.strip():
        return []
    try:
        embedding = _get_embedder().embed_query(query)
        results = _get_collection().query(
            query_embeddings=[embedding],
            n_results=max(1, min(n_results, 10)),
        )
        return results.get("documents", [[]])[0]
    except Exception:
        return []
