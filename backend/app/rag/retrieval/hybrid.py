import re

from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.models import Document, DocumentChunk
from app.rag.retrieval.keyword import keyword_search
from app.rag.retrieval.reranker import reciprocal_rank_fusion
from app.rag.retrieval.semantic import semantic_search
from app.rag.retrieval.query_processor import detect_topic


def _focused_queries(query: str) -> list[str]:
    """Add narrow legal-language variants without replacing the user's question."""
    topic = detect_topic(query)
    folded = query.casefold()
    variants: list[str] = []
    if topic == "PATENTS" and re.search(r"\b(?:section|sec\.?)\s*3\b", folded):
        variants.append("Patents Act section 3 inventions not patentable")
    elif topic == "PATENTS" and any(term in folded for term in ("not patentable", "cannot be patented", "cannot patent")):
        variants.append("Patents Act section 3 inventions not patentable")
    elif topic == "TRADEMARKS" and any(term in folded for term in ("registr", "ground", "refus", "prevent")):
        variants.append("Trade Marks Act section 9 absolute grounds section 11 relative grounds refusal of registration")
    elif topic == "ABS" and any(term in folded for term in ("approval", "commercial", "access")):
        variants.append("Biological Diversity Act section 3 prior approval access biological resources commercial utilisation")
    return variants


def _statute_filter(query: str):
    folded = query.casefold()
    statutes = (
        ("patents act", "%patents act%"),
        ("trade marks act", "%trade marks act%"),
        ("trademarks act", "%trade marks act%"),
        ("biological diversity act", "%biological diversity act%"),
        ("biodiversity act", "%biological diversity act%"),
        ("designs act", "%designs act%"),
        ("copyright act", "%copyright act%"),
        ("geographical indications act", "%geographical indications act%"),
    )
    return next((pattern for phrase, pattern in statutes if phrase in folded), None)


def _explicit_provision_matches(db: Session, query: str, jurisdiction: str) -> list[tuple]:
    match = re.search(r"\b(?:section|sec\.?)\s*(\d+[a-z]?(?:\(\d+\))?)", query, re.I)
    statute_pattern = _statute_filter(query)
    if not match or not statute_pattern:
        return []
    number = match.group(1)
    statement = select(DocumentChunk, Document).join(Document, Document.id == DocumentChunk.document_id)
    statement = statement.where(Document.file_name.ilike(statute_pattern))
    statement = statement.where(or_(
        DocumentChunk.provision.ilike(f"%section {number}%"),
        DocumentChunk.text.ilike(f"%section {number}%"),
    ))
    if "patents act" in query.casefold() and number == "3":
        # In the Indian Patents Act the heading is printed as “3. What are not
        # inventions”, rather than “Section 3”; include its continuation page.
        statement = select(DocumentChunk, Document).join(Document, Document.id == DocumentChunk.document_id).where(
            Document.file_name.ilike(statute_pattern),
            DocumentChunk.text.ilike("%3. What are not inventions%"),
        ).order_by(func.length(DocumentChunk.text).desc())
        heading = list(db.execute(statement.limit(1)).all())
        if not heading:
            return []
        chunk, document = heading[0]
        continuation = select(DocumentChunk, Document).join(Document, Document.id == DocumentChunk.document_id).where(
            Document.id == document.id,
            DocumentChunk.page_start == (chunk.page_start or 0) + 1,
            DocumentChunk.provision == chunk.provision,
        ).order_by(DocumentChunk.chunk_index)
        rows = [*heading, *db.execute(continuation.limit(2)).all()]
        return [(item, doc, 1.0) for item, doc in rows]
    rows = db.execute(statement.order_by(DocumentChunk.page_start, DocumentChunk.chunk_index).limit(4)).all()
    return [(chunk, document, 1.0) for chunk, document in rows]


def _registration_ground_matches(db: Session, query: str) -> list[tuple]:
    if detect_topic(query) != "TRADEMARKS":
        return []
    if not any(term in query.casefold() for term in ("registr", "ground", "refus", "prevent")):
        return []
    statement = select(DocumentChunk, Document).join(Document, Document.id == DocumentChunk.document_id)
    statement = statement.where(
        Document.file_name.ilike("%Trade Marks Act%"),
        or_(
            DocumentChunk.text.ilike("%relative grounds for refusal%"),
            DocumentChunk.text.ilike("%absolute grounds for refusal%"),
            DocumentChunk.text.ilike("%shall not be registered%"),
        ),
    )
    relevance = case(
        (DocumentChunk.text.ilike("%relative grounds for refusal%"), 3),
        (DocumentChunk.text.ilike("%absolute grounds for refusal%"), 2),
        else_=1,
    )
    rows = db.execute(statement.order_by(relevance.desc(), DocumentChunk.page_start, DocumentChunk.chunk_index).limit(4)).all()
    return [(chunk, document, 1.0) for chunk, document in rows]


def _patentability_matches(db: Session, query: str) -> list[tuple]:
    if detect_topic(query) != "PATENTS":
        return []
    folded = query.casefold()
    if not any(term in folded for term in ("not patentable", "cannot be patented", "cannot patent")):
        return []
    statement = select(DocumentChunk, Document).join(Document, Document.id == DocumentChunk.document_id).where(
        Document.file_name.ilike("%Patents Act%"),
        DocumentChunk.text.ilike("%INVENTIONS NOT PATENTABLE%"),
        DocumentChunk.text.ilike("%3. What are not inventions%"),
    ).order_by(func.length(DocumentChunk.text).desc())
    heading = list(db.execute(statement.limit(1)).all())
    if not heading:
        return []
    chunk, document = heading[0]
    continuation = select(DocumentChunk, Document).join(Document, Document.id == DocumentChunk.document_id).where(
        Document.id == document.id,
        DocumentChunk.page_start == (chunk.page_start or 0) + 1,
        DocumentChunk.provision == chunk.provision,
    ).order_by(DocumentChunk.chunk_index)
    rows = [*heading, *db.execute(continuation.limit(2)).all()]
    return [(item, doc, 1.0) for item, doc in rows]


def _biodiversity_approval_matches(db: Session, query: str) -> list[tuple]:
    if detect_topic(query) != "ABS":
        return []
    folded = query.casefold()
    if not any(term in folded for term in ("approval", "commercial", "access")):
        return []
    candidates: list[tuple] = []
    act_statement = select(DocumentChunk, Document).join(Document, Document.id == DocumentChunk.document_id).where(
        Document.file_name.ilike("%Biological Diversity Act%"),
        DocumentChunk.text.ilike("%previous approval of the National Biodiversity Authority%"),
        DocumentChunk.text.ilike("%biological resource%"),
    ).order_by(func.length(DocumentChunk.text).desc())
    candidates.extend(db.execute(act_statement.limit(1)).all())
    # Indian entities are covered by the prior-intimation provision; preserve
    # it beside Section 3 so one retrieval path does not conflate both routes.
    intimation_statement = select(DocumentChunk, Document).join(Document, Document.id == DocumentChunk.document_id).where(
        Document.file_name.ilike("%Biological Diversity Act%"),
        DocumentChunk.text.ilike("%prior intimation%"),
        DocumentChunk.text.ilike("%commercial utilization%"),
    ).order_by(DocumentChunk.page_start, DocumentChunk.chunk_index)
    candidates.extend(db.execute(intimation_statement.limit(1)).all())
    rules_statement = select(DocumentChunk, Document).join(Document, Document.id == DocumentChunk.document_id).where(
        Document.file_name.ilike("%Biological Diversity Rules%"),
        DocumentChunk.provision.ilike("%section 3(2)%"),
        DocumentChunk.text.ilike("%prior approval%"),
    ).order_by(DocumentChunk.page_start, DocumentChunk.chunk_index)
    candidates.extend(db.execute(rules_statement.limit(1)).all())
    seen: set[str] = set()
    return [
        (chunk, document, 1.0)
        for chunk, document in candidates
        if not (str(chunk.id) in seen or seen.add(str(chunk.id)))
    ]


def hybrid_search(db: Session, query: str, jurisdiction: str):
    if db.scalar(select(DocumentChunk.id).limit(1)) is None:
        return []
    queries = [query, *_focused_queries(query)]
    ranked_lists: list[list[tuple]] = []
    for candidate_query in queries:
        semantic = [item for item in semantic_search(db, candidate_query, jurisdiction, settings.retrieval_semantic_candidates) if item[2] >= settings.retrieval_min_similarity]
        keyword = keyword_search(db, candidate_query, jurisdiction, settings.retrieval_keyword_candidates)
        ranked_lists.extend((semantic, keyword))
    fused = reciprocal_rank_fusion(*ranked_lists)
    targeted = [
        *_explicit_provision_matches(db, query, jurisdiction),
        *_patentability_matches(db, query),
        *_registration_ground_matches(db, query),
        *_biodiversity_approval_matches(db, query),
    ]
    if targeted:
        # Exact statutory passages take precedence over broad semantic matches.
        seen: set[str] = set()
        unique_targeted = [item for item in targeted if not (str(item[0].id) in seen or seen.add(str(item[0].id)))]
        seen.update(str(item[0].id) for item in unique_targeted)
        fused = [*unique_targeted, *(item for item in fused if str(item[0].id) not in seen)]
    return fused[: settings.retrieval_final_context]
