class Embedder:
    """Placeholder embedder interface for future vector store integration."""

    def embed(self, texts: list[str]) -> list[list[float]]:
        raise NotImplementedError("Replace with OpenAI, Voyage, or local embedding model integration.")
