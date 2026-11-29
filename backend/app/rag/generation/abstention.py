from app.rag.generation.prompts import DISCLAIMER


def abstention(language: str, status: str, reason: str) -> dict:
    if language == "HINDI":
        answer = f"उपलब्ध स्रोतों के आधार पर मैं विश्वसनीय निष्कर्ष नहीं दे सकता। {reason}\n\n{DISCLAIMER}"
    else:
        answer = f"I can’t provide a reliable conclusion from the available sources. {reason}\n\n{DISCLAIMER}"
    return {"answer": answer, "evidence_status": status, "abstained": True, "citations": []}
