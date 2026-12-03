from dataclasses import dataclass
import os
from pathlib import Path
import shutil

from app.core.exceptions import ServiceUnavailableError


@dataclass
class ExtractedPage:
    page_number: int
    text: str
    needs_ocr: bool
    ocr_performed: bool = False


def extract_pdf(
    path: Path,
    *,
    ocr: bool = False,
    ocr_languages: str = "eng",
    tessdata: Path | None = None,
) -> list[ExtractedPage]:
    try:
        import fitz
    except ImportError as exc:
        raise ServiceUnavailableError("Install PyMuPDF with `pip install pymupdf` to extract PDF text") from exc
    pages = []
    # PyMuPDF locates Tesseract through PATH. The Windows installer does not
    # always add its directory to PATH for already-open shells/services.
    tesseract_dir = Path(r"C:\Program Files\Tesseract-OCR")
    if not shutil.which("tesseract") and (tesseract_dir / "tesseract.exe").exists():
        os.environ["PATH"] = f"{tesseract_dir}{os.pathsep}{os.environ.get('PATH', '')}"
    with fitz.open(path) as pdf:
        for number, page in enumerate(pdf, 1):
            text = page.get_text("text", sort=True)
            needs_ocr = len(text.strip()) < 40
            ocr_performed = False
            if ocr and needs_ocr:
                try:
                    text_page = page.get_textpage_ocr(
                        flags=3,
                        language=ocr_languages,
                        dpi=150,
                        full=True,
                        tessdata=str(tessdata) if tessdata else None,
                    )
                    ocr_text = page.get_text("text", textpage=text_page, sort=True)
                    if len(ocr_text.strip()) > len(text.strip()):
                        text = ocr_text
                        ocr_performed = True
                        needs_ocr = len(text.strip()) < 40
                except Exception:
                    # Keep native extraction and expose the unresolved page to
                    # the ingestion gate instead of hiding OCR/model failures.
                    pass
            pages.append(ExtractedPage(number, text, needs_ocr, ocr_performed))
    return pages
