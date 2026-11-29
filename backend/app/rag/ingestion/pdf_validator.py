from pathlib import Path

from app.core.exceptions import ServiceUnavailableError


def validate_pdf(path: Path) -> tuple[int, bool]:
    try:
        import fitz
    except ImportError as exc:
        raise ServiceUnavailableError("PyMuPDF is required to validate and inspect PDF pages") from exc
    document = fitz.open(path)
    if document.needs_pass:
        document.close()
        raise ValueError("PDF is password protected")
    pages = len(document)
    document.close()
    return pages, pages > 0
