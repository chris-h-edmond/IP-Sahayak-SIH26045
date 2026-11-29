def citation_correctness(expected_ids: set[str], cited_ids: list[str]) -> float:
    if not cited_ids:
        return 0.0
    return sum(item in expected_ids for item in cited_ids) / len(cited_ids)


def citation_completeness(expected_ids: set[str], cited_ids: list[str]) -> float:
    if not expected_ids:
        return 0.0
    return sum(item in cited_ids for item in expected_ids) / len(expected_ids)
