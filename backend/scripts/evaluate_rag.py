"""Run retrieval evaluation only after human review has completed the gold dataset."""
import csv
import json
from pathlib import Path
from app.core.config import settings


def main() -> None:
    path = settings.data_dir / "evaluation" / "evaluation_questions.csv"
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    unverified = [row["question_id"] for row in rows if row.get("citation_verified", "").upper() != "TRUE"]
    output = settings.data_dir / "processed" / "evaluation" / "readiness.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    report = {"dataset_rows": len(rows), "verified_rows": len(rows) - len(unverified), "unverified_question_ids": unverified, "metrics": None, "note": "No evaluation metrics are generated until gold answers and citations are manually verified."}
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    if unverified:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
