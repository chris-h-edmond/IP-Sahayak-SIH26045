from functools import lru_cache

from app.core.config import settings
from app.rag.embeddings.provider import EmbeddingProvider


class MultilingualE5Provider(EmbeddingProvider):
    def __init__(self) -> None:
        self._model = None

    @property
    def model_version(self) -> str:
        return settings.embedding_model

    def embed(self, texts: list[str], *, is_query: bool = False) -> list[list[float]]:
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:
            raise RuntimeError("Install sentence-transformers and download the configured embedding model") from exc
        if self._model is None:
            self._model = SentenceTransformer(settings.embedding_model, cache_folder=str(settings.model_cache_dir))
            dimension = self._model.get_embedding_dimension()
            if dimension != settings.embedding_dimension:
                raise ValueError(f"Configured vector dimension {settings.embedding_dimension} does not match model dimension {dimension}")
        prefix = "query: " if is_query else "passage: "
        model_inputs = [prefix + text for text in texts]
        lengths = [len(tokens) for tokens in self._model.tokenizer(model_inputs, truncation=False)["input_ids"]]
        too_long = max(lengths, default=0)
        if too_long > self._model.max_seq_length:
            raise ValueError(
                f"Embedding input has {too_long} tokens; model limit is {self._model.max_seq_length}. "
                "Re-chunk the source before embedding to avoid silent truncation."
            )
        vectors = self._model.encode(model_inputs, normalize_embeddings=True, convert_to_numpy=True)
        return vectors.tolist()

    def count_passage_tokens(self, text: str) -> int:
        """Count model tokens including the retrieval prefix, without truncation."""
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:
            raise RuntimeError("Install sentence-transformers to count embedding tokens") from exc
        if self._model is None:
            self._model = SentenceTransformer(settings.embedding_model, cache_folder=str(settings.model_cache_dir))
            dimension = self._model.get_embedding_dimension()
            if dimension != settings.embedding_dimension:
                raise ValueError(f"Configured vector dimension {settings.embedding_dimension} does not match model dimension {dimension}")
        return len(self._model.tokenizer("passage: " + text, truncation=False)["input_ids"])


@lru_cache
def get_embedding_provider() -> MultilingualE5Provider:
    return MultilingualE5Provider()
