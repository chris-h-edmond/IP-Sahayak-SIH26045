import csv
from pathlib import Path


def load_metadata(path: Path) -> dict[str, dict[str, str]]:
    if not path.exists():
        return {}
    with path.open(encoding="utf-8-sig", newline="") as source:
        return {row["file_name"]: row for row in csv.DictReader(source) if row.get("file_name")}
