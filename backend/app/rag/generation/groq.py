import httpx

from app.core.config import settings
from app.rag.generation.llm_provider import LLMProvider


class GroqProvider(LLMProvider):
    def __init__(self) -> None:
        if not settings.groq_api_key:
            raise RuntimeError("GROQ_API_KEY is not configured")
        self.client = httpx.Client(
            base_url="https://api.groq.com/openai/v1/",
            headers={"Authorization": f"Bearer {settings.groq_api_key}"},
            timeout=httpx.Timeout(60.0, connect=10.0),
        )

    def generate(self, prompt: str) -> str:
        response = self.client.post(
            "chat/completions",
            json={
                "model": settings.groq_model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.2,
            },
        )
        if response.is_error:
            raise RuntimeError(f"Groq request failed (HTTP {response.status_code})")
        try:
            content = response.json()["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError("Groq returned an invalid chat completion") from exc
        if not isinstance(content, str) or not content.strip():
            raise RuntimeError("Groq returned an empty response")
        return content.strip()
