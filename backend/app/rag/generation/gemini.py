from functools import lru_cache
from google import genai

from app.core.config import settings
from app.rag.generation.llm_provider import LLMProvider


class GeminiProvider(LLMProvider):
    def __init__(self) -> None:
        if not settings.gemini_api_key:
            raise RuntimeError("GEMINI_API_KEY is not configured")
        self.client = genai.Client(api_key=settings.gemini_api_key)

    def generate(self, prompt: str) -> str:
        response = self.client.models.generate_content(model=settings.gemini_model, contents=prompt)
        if not response.text:
            raise RuntimeError("Gemini returned an empty response")
        return response.text.strip()


@lru_cache
def get_llm_provider() -> GeminiProvider:
    return GeminiProvider()
