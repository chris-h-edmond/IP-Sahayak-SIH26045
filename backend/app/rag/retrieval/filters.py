from sqlalchemy import Select, or_
from app.db.models import Document


def apply_jurisdiction_filter(statement: Select, jurisdiction: str) -> Select:
    value = jurisdiction.upper()
    if value == "AUTO":
        return statement
    if value == "INTERNATIONAL":
        target = "INTERNATIONAL"
    else:
        target = "INDIA"
    # Keep unknown-jurisdiction candidates visible for retrieval; evidence
    # verification still prevents them from supporting a legal conclusion.
    return statement.where(or_(Document.jurisdiction == target, Document.jurisdiction == "UNKNOWN"))
