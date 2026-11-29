def binary_review_score(reviewed_claims: list[bool]) -> float | None:
    return sum(reviewed_claims) / len(reviewed_claims) if reviewed_claims else None
