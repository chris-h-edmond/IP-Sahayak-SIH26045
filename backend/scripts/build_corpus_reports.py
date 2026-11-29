"""Create inventory and provisional feature mapping from file names and audit output.

Filename-derived classifications are always labelled for content review and must not
be treated as verified feature support.
"""
import csv
from pathlib import Path
from app.core.config import settings
from app.rag.ingestion.scanner import scan_pdfs

FEATURES = {
    "MVP1": "Multilingual RAG chatbot",
    "MVP2": "Curated legal knowledge base",
    "MVP3": "Source-cited answers",
    "MVP4": "Jurisdiction selection",
    "MVP5": "Intellectual property guidance",
    "MVP6": "Ayurvedic formulation classification",
    "MVP7": "Access and Benefit Sharing",
    "MVP8": "Traditional knowledge and prior-art guidance",
    "MVP9": "English and Hindi support",
    "MVP10": "Disclaimer and uncertainty handling",
}


def candidate_features(name: str) -> list[str]:
    low = name.casefold()
    result = ["MVP2"]
    is_ipr = any(word in low for word in ("patent", "trade mark", "trademark", "geographical", "gi_", "copyright", "design", "plant_variet", "madrid", "hague", "trips", "pct_"))
    is_ayurveda = any(word in low for word in ("ayur", "drug", "formulary", "pharmacop", "fssai"))
    is_abs = any(word in low for word in ("biological diversity", "gnabs", "benefit", "nagoya", "sbb", "biodiversity"))
    is_tk = any(word in low for word in ("traditional knowledge", "wipo_treaty", "nagoya", "patent", "tk"))
    is_source = any(word in low for word in ("act", "rules", "regulations", "treaty", "agreement", "protocol", "gazette", "order", "guidelines"))
    if is_source and "academy" not in low:
        result.append("MVP3")
        result.append("MVP4")
    if is_ipr:
        result.append("MVP5")
    if is_ayurveda:
        result.append("MVP6")
    if is_abs:
        result.append("MVP7")
    if is_tk:
        result.append("MVP8")
    if "hindi" in low:
        result.append("MVP9")
    return sorted(set(result))


def write(path: Path, fields: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as out:
        writer = csv.DictWriter(out, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    files = scan_pdfs(settings.data_dir / "raw")
    audit_path = settings.data_dir / "processed" / "audit" / "audit_report.csv"
    audit = {}
    if audit_path.exists():
        with audit_path.open(encoding="utf-8-sig", newline="") as source:
            audit = {r["file_name"]: r for r in csv.DictReader(source)}
    inventory, mappings = [], []
    for index, item in enumerate(files, 1):
        report = audit.get(item.path.name, {})
        tags = candidate_features(item.path.name)
        inventory.append({"document_id": f"DOC-{index:03d}", "file_name": item.path.name, "sha256": item.sha256, "size_bytes": item.size_bytes, "pdf_signature_valid": item.valid_pdf_signature, "pages": report.get("pages", ""), "audit_status": report.get("status", "NOT_AUDITED"), "content_review_status": "PENDING_CONTENT_VERIFICATION"})
        for feature_id in tags:
            mappings.append({"document_id": f"DOC-{index:03d}", "file_name": item.path.name, "feature_id": feature_id, "feature_name": FEATURES[feature_id], "mapping_basis": "FILENAME_HEURISTIC_ONLY", "review_status": "PENDING_CONTENT_VERIFICATION"})
    write(settings.data_dir / "metadata" / "document_inventory.csv", ["document_id", "file_name", "sha256", "size_bytes", "pdf_signature_valid", "pages", "audit_status", "content_review_status"], inventory)
    write(settings.data_dir / "metadata" / "document_feature_mapping.csv", ["document_id", "file_name", "feature_id", "feature_name", "mapping_basis", "review_status"], mappings)
    coverage = []
    for key, label in FEATURES.items():
        matched = [r for r in mappings if r["feature_id"] == key]
        coverage.append({"feature_id": key, "feature_name": label, "candidate_document_count": len(matched), "candidate_documents": " | ".join(r["file_name"] for r in matched), "coverage_status": "CANDIDATES_ONLY_CONTENT_REVIEW_REQUIRED" if matched else "NO_CANDIDATE_DOCUMENTS_FOUND"})
    write(settings.data_dir / "processed" / "audit" / "feature_coverage_report.csv", ["feature_id", "feature_name", "candidate_document_count", "candidate_documents", "coverage_status"], coverage)
    print(f"Documents inventoried: {len(inventory)}; provisional mappings: {len(mappings)}")


if __name__ == "__main__":
    main()
