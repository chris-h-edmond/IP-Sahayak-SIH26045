from dataclasses import dataclass
from pathlib import Path
from collections.abc import Callable

from app.rag.ingestion.language_detector import detect_language
from app.rag.ingestion.pdf_extractor import extract_pdf
from app.rag.ingestion.pdf_validator import validate_pdf
from app.rag.processing.chunker import TextChunk, chunk_pages
from app.rag.processing.text_cleaner import clean_text


@dataclass
class PreparedDocument:
    pages: list[tuple[int, str]]
    chunks: list[TextChunk]
    language: str
    ocr_required_pages: list[int]
    ocr_completed: bool


def prepare_document(
    path: Path,
    token_counter: Callable[[str], int],
    ocr_dir: Path | None = None,
    *,
    tessdata_dir: Path | None = None,
    ocr_languages: str = "eng",
) -> PreparedDocument:
    expected_pages, _ = validate_pdf(path)
    extracted = extract_pdf(
        path,
        ocr=True,
        ocr_languages=ocr_languages,
        tessdata=tessdata_dir,
    )
    if len(extracted) != expected_pages:
        raise ValueError(f"Page count changed during extraction: expected {expected_pages}, got {len(extracted)}")
    ocr_completed = any(page.ocr_performed for page in extracted)
    ocr_required_pages = [page.page_number for page in extracted if page.needs_ocr]
    pages = [(page.page_number, clean_text(page.text)) for page in extracted]
    chunks = chunk_pages(pages, token_counter=token_counter)
    language = detect_language("\n".join(text for _, text in pages))
    return PreparedDocument(pages, chunks, language, ocr_required_pages, ocr_completed)
