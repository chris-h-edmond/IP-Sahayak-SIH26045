from app.rag.evaluation.retrieval_metrics import mean_reciprocal_rank, precision_at_k, recall_at_k


def score_retrieval(relevant_ids: set[str], retrieved_ids: list[str]) -> dict[str, float]:
    return {
        "precision_at_5": precision_at_k(relevant_ids, retrieved_ids, 5),
        "recall_at_5": recall_at_k(relevant_ids, retrieved_ids, 5),
        "mrr": mean_reciprocal_rank(relevant_ids, retrieved_ids),
    }
