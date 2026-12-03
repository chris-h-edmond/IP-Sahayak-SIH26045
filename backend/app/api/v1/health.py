from fastapi import APIRouter
from sqlalchemy import text
from app.core.config import settings
from app.db.connection import engine

router = APIRouter(tags=["health"])


@router.get("/health")
def health():
    try:
        if engine is None:
            raise RuntimeError("PostgreSQL driver unavailable")
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        database = "connected"
    except Exception:
        database = "unavailable"
    return {"status": "ok" if database == "connected" else "degraded", "database": database, "environment": settings.environment}


@router.get("/models/status")
def models_status():
    active_provider = settings.llm_provider.strip().lower()
    active_key_configured = bool(settings.groq_api_key) if active_provider == "groq" else bool(settings.gemini_api_key) if active_provider == "gemini" else False
    active_model = settings.groq_model if active_provider == "groq" else settings.gemini_model if active_provider == "gemini" else None
    return {
        "llm_provider": active_provider,
        "llm_configured": active_key_configured,
        "llm_model": active_model,
        "groq_configured": bool(settings.groq_api_key),
        "groq_model": settings.groq_model,
        "gemini_configured": bool(settings.gemini_api_key),
        "gemini_model": settings.gemini_model,
        "embedding_model": settings.embedding_model,
        "embedding_dimension": settings.embedding_dimension,
        "embedding_runtime": "sentence-transformers optional dependency",
        "ocr_runtime": "PyMuPDF page OCR via Tesseract; eng and hin language data required",
    }
