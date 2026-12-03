from sqlalchemy.orm import Session
import re

from app.rag.domains.formulation import FormulationFacts, classification_query, missing_information
from app.rag.generation.abstention import abstention
from app.rag.generation.citation_builder import build_citations
from app.rag.generation.citation_validator import validate_citation_markers
from app.rag.generation.llm_provider import get_llm_provider
from app.rag.generation.prompts import DISCLAIMER, build_prompt
from app.rag.retrieval.evidence_validator import validate_evidence
from app.rag.retrieval.hybrid import hybrid_search
from app.rag.retrieval.query_classifier import classify_query
from app.rag.retrieval.query_processor import detect_query_language, detect_topic, is_in_scope


def _extractive_fallback(question: str, citations: list[dict], language: str) -> str | None:
    """Return up to three query-relevant source sentences with server-authored citations."""
    if not citations:
        return None
    stopwords = {
        "what", "which", "who", "where", "when", "why", "how", "does", "do", "can", "could",
        "is", "are", "the", "a", "an", "of", "to", "in", "for", "from", "and", "or", "it",
        "this", "that", "with", "by", "about", "kinds", "kind", "protect", "protected",
    }
    terms = {word.casefold() for word in re.findall(r"[\w-]+", question) if word.casefold() not in stopwords}
    candidates: list[tuple[int, int, int, str, str]] = []
    for citation_index, citation in enumerate(citations):
        excerpt = re.sub(r"\s+", " ", citation.get("excerpt", "")).strip()
        sentences = re.split(r"(?<=[.!?])\s+", excerpt)
        for sentence_index, sentence in enumerate(sentences):
            sentence = sentence.strip(" \t\r\n-–—")
            words = {word.casefold() for word in re.findall(r"[\w-]+", sentence)}
            overlap = len(terms & words)
            if overlap and len(sentence) >= 35:
                candidates.append((overlap, -citation_index, -sentence_index, sentence, citation["citation_id"]))
    if not candidates:
        return None
    selected: list[tuple[str, str]] = []
    covered: set[str] = set()
    while candidates and len(selected) < 3:
        best = max(
            candidates,
            key=lambda item: (len(terms & {w.casefold() for w in re.findall(r"[\w-]+", item[3])} - covered), item[0], item[1], item[2]),
        )
        newly_covered = terms & {w.casefold() for w in re.findall(r"[\w-]+", best[3])} - covered
        if not newly_covered:
            break
        selected.append((best[3], best[4]))
        covered.update(newly_covered)
        candidates.remove(best)
    if not selected:
        return None
    if language == "HINDI":
        prefix = "प्राप्त अंग्रेज़ी स्रोत में लिखा है: "
    else:
        prefix = "The retrieved source states: "
    return prefix + " ".join(f"“{sentence}” [{citation_id}]" for sentence, citation_id in selected)


def _contextualize_question(question: str, history: list[dict]) -> str:
    previous_questions = [item["content"] for item in history if item.get("role") == "user"]
    if not previous_questions:
        return question
    folded = question.casefold().strip()
    follow_up = folded.startswith((
        "what about", "how about", "and ", "what if", "does it", "can it", "is it", "is that",
        "does that", "can that", "would that", "could that", "there", "in that case",
    ))
    return f"{previous_questions[-1]} {question}" if follow_up else question


class RAGService:
    def answer(self, db: Session, question: str, jurisdiction: str, language: str, conversation_history: list[dict] | None = None) -> dict:
        history = conversation_history or []
        contextual_query = _contextualize_question(question, history)
        classification = classify_query(contextual_query, jurisdiction, language)
        language = detect_query_language(question, language)
        topic = classification["topic"] if classification["topic"] != "GENERAL" else detect_topic(question)
        jurisdiction = classification["jurisdiction"]
        if not is_in_scope(contextual_query):
            return {**abstention(language, "OUT_OF_SCOPE", "This assistant is limited to intellectual property, Ayurveda, food regulation, biodiversity and related treaty questions."), "topic": topic, "language": language, "jurisdiction": jurisdiction}
        query = contextual_query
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
            answer = _extractive_fallback(question, citations, language)
            if answer is None:
                return {"answer": "The answer service is unavailable and no relevant source sentence could be safely quoted.\n\n" + DISCLAIMER, "evidence_status": "INSUFFICIENT_EVIDENCE", "abstained": True, "citations": citations, "topic": topic, "language": language, "jurisdiction": jurisdiction, "error_code": type(exc).__name__}
        if not validate_citation_markers(answer, citations):
            answer = _extractive_fallback(question, citations, language)
            if answer is None or not validate_citation_markers(answer, citations):
                return {**abstention(language, "INSUFFICIENT_EVIDENCE", "The generated answer did not contain a verifiable citation marker and no source sentence could be safely quoted."), "topic": topic, "language": language, "jurisdiction": jurisdiction, "citations": citations}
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
