from dataclasses import dataclass
from pathlib import Path

from app.core.exceptions import ServiceUnavailableError


@dataclass
class ExtractedPage:
    page_number: int
    text: str
    needs_ocr: bool


def extract_pdf(path: Path) -> list[ExtractedPage]:
    try:
        import fitz
    except ImportError as exc:
        raise ServiceUnavailableError("Install PyMuPDF with `pip install pymupdf` to extract PDF text") from exc
    pages = []
    with fitz.open(path) as pdf:
        for number, page in enumerate(pdf, 1):
            text = page.get_text("text", sort=True)
            pages.append(ExtractedPage(number, text, len(text.strip()) < 40))
    return pages
