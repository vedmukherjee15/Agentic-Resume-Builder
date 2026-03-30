class VectorStore:
    """Placeholder vector store contract for Chroma, FAISS, or pgvector."""

    def upsert(self, documents: list[dict[str, str]]) -> None:
        raise NotImplementedError

    def search(self, query: str, top_k: int = 5) -> list[dict[str, str]]:
        raise NotImplementedError
