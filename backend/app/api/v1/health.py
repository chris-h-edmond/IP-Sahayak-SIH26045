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
    return {
        "gemini_configured": bool(settings.gemini_api_key),
        "gemini_model": settings.gemini_model,
        "embedding_model": settings.embedding_model,
        "embedding_dimension": settings.embedding_dimension,
        "embedding_runtime": "sentence-transformers optional dependency",
        "ocr_runtime": "OCRmyPDF and Tesseract must be installed separately",
    }
