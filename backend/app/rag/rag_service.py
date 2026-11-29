from sqlalchemy.orm import Session

from app.rag.domains.abs import scope_prompt as abs_scope
from app.rag.domains.formulation import FormulationFacts, classification_query, missing_information
from app.rag.domains.ipr import scope_prompt as ipr_scope
from app.rag.domains.traditional_knowledge import scope_prompt as tk_scope
from app.rag.generation.abstention import abstention
from app.rag.generation.citation_builder import build_citations
from app.rag.generation.citation_validator import validate_citation_markers
from app.rag.generation.gemini import get_llm_provider
from app.rag.generation.prompts import DISCLAIMER, build_prompt
from app.rag.retrieval.evidence_validator import validate_evidence
from app.rag.retrieval.hybrid import hybrid_search
from app.rag.retrieval.query_classifier import classify_query
from app.rag.retrieval.query_processor import detect_query_language, detect_topic, is_in_scope


def _domain_query(question: str, jurisdiction: str, topic: str) -> str:
    if topic == "ABS":
        return abs_scope(question, jurisdiction)
    if topic == "TRADITIONAL_KNOWLEDGE":
        return tk_scope(question, jurisdiction)
    if topic in {"PATENTS", "TRADEMARKS", "GI", "COPYRIGHT", "DESIGNS"}:
        return ipr_scope(question, jurisdiction)
    return question


class RAGService:
    def answer(self, db: Session, question: str, jurisdiction: str, language: str, conversation_history: list[dict] | None = None) -> dict:
        history = conversation_history or []
        previous_questions = [item["content"] for item in history if item.get("role") == "user"][-3:]
        contextual_query = " ".join([*previous_questions, question]).strip()
        classification = classify_query(contextual_query, jurisdiction, language)
        language = detect_query_language(question, language)
        topic = classification["topic"] if classification["topic"] != "GENERAL" else detect_topic(question)
        jurisdiction = classification["jurisdiction"]
        if not is_in_scope(contextual_query):
            return {**abstention(language, "OUT_OF_SCOPE", "This assistant is limited to intellectual property, Ayurveda, food regulation, biodiversity and related treaty questions."), "topic": topic, "language": language, "jurisdiction": jurisdiction}
        query = _domain_query(contextual_query, jurisdiction, topic)
        try:
            matches = hybrid_search(db, query, jurisdiction)
        except Exception as exc:
            return {**abstention(language, "INSUFFICIENT_EVIDENCE", "The knowledge index or embedding service is unavailable."), "topic": topic, "language": language, "jurisdiction": jurisdiction, "error_code": type(exc).__name__}
        citations = build_citations(matches)
        evidence_status, issues = validate_evidence(matches)
        if evidence_status not in {"SUPPORTED", "PARTIALLY_SUPPORTED"}:
            reason = "Retrieved source versions conflict." if evidence_status == "CONFLICTING_SOURCES" else "No relevant source passages were found in the indexed corpus." if evidence_status == "INSUFFICIENT_EVIDENCE" else "Retrieved material has not passed source and version review."
            return {**abstention(language, evidence_status, reason), "topic": topic, "language": language, "jurisdiction": jurisdiction, "citations": citations, "evidence_notes": issues}
        if evidence_status == "PARTIALLY_SUPPORTED":
            matches = [item for item in matches if item[1].review_status == "VERIFIED"]
            citations = build_citations(matches)
        evidence = [{"citation_id": c["citation_id"], "document": c["document_name"], "provision": c["provision"], "pages": [c["page_start"], c["page_end"]], "excerpt": c["excerpt"]} for c in citations]
        prompt = build_prompt(question, jurisdiction, language, evidence, history)
        try:
            answer = get_llm_provider().generate(prompt)
        except Exception as exc:
            return {"answer": "The answer service is unavailable. No legal conclusion was generated.\n\n" + DISCLAIMER, "evidence_status": "INSUFFICIENT_EVIDENCE", "abstained": True, "citations": citations, "topic": topic, "language": language, "jurisdiction": jurisdiction, "error_code": type(exc).__name__}
        if not validate_citation_markers(answer, citations):
            return {**abstention(language, "INSUFFICIENT_EVIDENCE", "The generated answer did not contain a verifiable citation marker."), "topic": topic, "language": language, "jurisdiction": jurisdiction, "citations": citations}
        if evidence_status == "PARTIALLY_SUPPORTED":
            caveat = "Some retrieved sources have not been verified and were excluded from this response." if language != "HINDI" else "कुछ प्राप्त स्रोतों का सत्यापन नहीं हुआ है, इसलिए उन्हें इस उत्तर में शामिल नहीं किया गया।"
            answer += "\n\n" + caveat
        return {"answer": answer, "evidence_status": evidence_status, "abstained": False, "citations": citations, "topic": topic, "language": language, "jurisdiction": jurisdiction}

    def classify_formulation(self, db: Session, facts: FormulationFacts) -> dict:
        missing = missing_information(facts)
        if missing:
            return {"preliminary_category": "UNCERTAIN_INSUFFICIENT_INFORMATION", "evidence_status": "INSUFFICIENT_EVIDENCE", "reasoning": "A preliminary classification cannot be supported with the current facts.", "missing_information": missing, "citations": [], "disclaimer": DISCLAIMER}
        result = self.answer(db, classification_query(facts), "INDIA", "ENGLISH")
        if result["abstained"]:
            category = "UNCERTAIN_INSUFFICIENT_INFORMATION"
        else:
            import re
            allowed = {"CLASSICAL_AYURVEDIC_MEDICINE", "PATENT_OR_PROPRIETARY_AYURVEDIC_MEDICINE", "NEW_OR_NON_CLASSICAL_DRUG", "PHYTOPHARMACEUTICAL", "AYURVEDA_AAHARA", "COSMETIC", "UNCERTAIN_INSUFFICIENT_INFORMATION"}
            match = re.search(r"(?im)^CATEGORY:\s*([A-Z_]+)\s*$", result["answer"])
            category = match.group(1) if match and match.group(1) in allowed else "UNCERTAIN_INSUFFICIENT_INFORMATION"
        return {"preliminary_category": category, "evidence_status": result["evidence_status"], "reasoning": result["answer"], "missing_information": [], "citations": result.get("citations", []), "disclaimer": DISCLAIMER}


rag_service = RAGService()
