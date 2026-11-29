def precision_at_k(relevant_ids: set[str], retrieved_ids: list[str], k: int = 5) -> float:
    if not retrieved_ids[:k]:
        return 0.0
    return sum(item in relevant_ids for item in retrieved_ids[:k]) / len(retrieved_ids[:k])


def recall_at_k(relevant_ids: set[str], retrieved_ids: list[str], k: int = 5) -> float:
    if not relevant_ids:
        return 0.0
    return sum(item in relevant_ids for item in retrieved_ids[:k]) / len(relevant_ids)


def mean_reciprocal_rank(relevant_ids: set[str], retrieved_ids: list[str]) -> float:
    return next((1.0 / rank for rank, item in enumerate(retrieved_ids, 1) if item in relevant_ids), 0.0)
