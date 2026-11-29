from dataclasses import dataclass
from pathlib import Path
from collections.abc import Callable
import shutil

from app.rag.ingestion.language_detector import detect_language
from app.rag.ingestion.pdf_extractor import extract_pdf
from app.rag.ingestion.pdf_validator import validate_pdf
from app.rag.ingestion.ocr_processor import ocr_pdf
from app.rag.processing.chunker import TextChunk, chunk_pages
from app.rag.processing.text_cleaner import clean_text


@dataclass
class PreparedDocument:
    pages: list[tuple[int, str]]
    chunks: list[TextChunk]
    language: str
    ocr_required_pages: list[int]
    ocr_completed: bool


def prepare_document(path: Path, token_counter: Callable[[str], int], ocr_dir: Path | None = None) -> PreparedDocument:
    expected_pages, _ = validate_pdf(path)
    extracted = extract_pdf(path)
    if len(extracted) != expected_pages:
        raise ValueError(f"Page count changed during extraction: expected {expected_pages}, got {len(extracted)}")
    ocr_completed = False
    ocr_required_pages = [page.page_number for page in extracted if page.needs_ocr]
    if ocr_required_pages and ocr_dir is not None and shutil.which("ocrmypdf"):
        destination = ocr_dir / f"{path.stem}_ocr.pdf"
        try:
            ocr_pdf(path, destination)
            extracted = extract_pdf(destination)
            ocr_completed = True
            ocr_required_pages = [page.page_number for page in extracted if page.needs_ocr]
        except Exception:
            # Preserve original extraction and leave the OCR need visible in the result.
            ocr_completed = False
    pages = [(page.page_number, clean_text(page.text)) for page in extracted]
    chunks = chunk_pages(pages, token_counter=token_counter)
    language = detect_language("\n".join(text for _, text in pages))
    return PreparedDocument(pages, chunks, language, ocr_required_pages, ocr_completed)
