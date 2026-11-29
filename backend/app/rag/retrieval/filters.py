from sqlalchemy import Select
from app.db.models import Document


def apply_jurisdiction_filter(statement: Select, jurisdiction: str) -> Select:
    value = jurisdiction.upper()
    if value == "AUTO":
        return statement
    if value == "INTERNATIONAL":
        return statement.where(Document.jurisdiction == "INTERNATIONAL")
    return statement.where(Document.jurisdiction == "INDIA")
