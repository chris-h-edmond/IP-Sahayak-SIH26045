import shutil
import subprocess
from pathlib import Path


def ocr_pdf(source: Path, destination: Path, languages: str = "eng+hin") -> None:
    executable = shutil.which("ocrmypdf")
    if not executable:
        raise RuntimeError("OCRmyPDF is not installed; install OCRmyPDF and Tesseract language packs eng and hin")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.unlink(missing_ok=True)
    subprocess.run([executable, "--skip-text", "--deskew", "--rotate-pages", "-l", languages, str(source), str(destination)], check=True)
