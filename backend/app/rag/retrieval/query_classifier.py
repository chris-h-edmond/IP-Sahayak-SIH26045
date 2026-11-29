from app.rag.retrieval.query_processor import detect_topic
from app.rag.retrieval.query_processor import detect_jurisdiction, detect_query_language


def classify_query(query: str, jurisdiction: str = "AUTO", language: str = "AUTO") -> dict[str, str]:
    return {
        "topic": detect_topic(query),
        "jurisdiction": detect_jurisdiction(query, jurisdiction),
        "language": detect_query_language(query, language),
    }
