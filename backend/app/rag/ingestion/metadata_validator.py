REQUIRED_FIELDS = ("document_id", "file_name", "jurisdiction", "authority", "document_type", "language")


def validate_metadata(row: dict[str, str]) -> list[str]:
    return [field for field in REQUIRED_FIELDS if not row.get(field, "").strip()]
