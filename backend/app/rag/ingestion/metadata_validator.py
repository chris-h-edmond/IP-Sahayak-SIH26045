REQUIRED_FIELDS = ("document_id", "file_name", "jurisdiction", "authority", "document_type", "language")


def validate_metadata(row: dict[str, str]) -> list[str]:
    return [field for field in REQUIRED_FIELDS if not row.get(field, "").strip()]


def resolve_review_status(row: dict[str, str], missing_fields: list[str]) -> str:
    """Honor an explicit project-owner source signoff while retaining metadata gaps."""
    if (
        row.get("review_status", "").strip().upper() == "VERIFIED"
        and row.get("review_basis", "").strip().upper() == "USER_CONFIRMED_OFFICIAL_DOWNLOAD"
    ):
        return "VERIFIED"
    return row.get("review_status", "").strip().upper() if not missing_fields else "UNVERIFIED"
