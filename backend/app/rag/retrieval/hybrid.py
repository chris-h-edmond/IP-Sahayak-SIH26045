from sqlalchemy.orm import Session
from app.core.config import settings
from app.rag.retrieval.keyword import keyword_search
from app.rag.retrieval.reranker import reciprocal_rank_fusion
from app.rag.retrieval.semantic import semantic_search


def hybrid_search(db: Session, query: str, jurisdiction: str):
    semantic = [item for item in semantic_search(db, query, jurisdiction, settings.retrieval_semantic_candidates) if item[2] >= settings.retrieval_min_similarity]
    keyword = keyword_search(db, query, jurisdiction, settings.retrieval_keyword_candidates)
    fused = reciprocal_rank_fusion(semantic, keyword)
    return fused[: settings.retrieval_final_context]
