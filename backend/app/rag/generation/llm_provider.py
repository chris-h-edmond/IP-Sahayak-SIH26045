from abc import ABC, abstractmethod
from functools import lru_cache

from app.core.config import settings


class LLMProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str) -> str: ...


@lru_cache
def get_llm_provider() -> LLMProvider:
    provider = settings.llm_provider.strip().lower()
    if provider == "groq":
        from app.rag.generation.groq import GroqProvider

        return GroqProvider()
    if provider == "gemini":
        from app.rag.generation.gemini import GeminiProvider

        return GeminiProvider()
    raise RuntimeError(f"Unsupported LLM_PROVIDER: {provider}")
