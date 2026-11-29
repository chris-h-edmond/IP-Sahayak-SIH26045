from dataclasses import dataclass
from pathlib import Path
import hashlib


@dataclass(frozen=True)
class ScannedFile:
    path: Path
    sha256: str
    valid_pdf_signature: bool
    size_bytes: int


def scan_pdfs(root: Path) -> list[ScannedFile]:
    results: list[ScannedFile] = []
    for path in sorted(root.rglob("*.pdf")):
        digest = hashlib.sha256()
        with path.open("rb") as source:
            header = source.read(8)
            digest.update(header)
            for block in iter(lambda: source.read(1024 * 1024), b""):
                digest.update(block)
        results.append(ScannedFile(path, digest.hexdigest(), header.startswith(b"%PDF-"), path.stat().st_size))
    return results
