def reciprocal_rank_fusion(*ranked_lists: list[tuple], k: int = 60) -> list[tuple]:
    fused: dict[str, tuple[tuple, float]] = {}
    for results in ranked_lists:
        for rank, item in enumerate(results, 1):
            chunk = item[0]
            key = str(chunk.id)
            prior = fused.get(key, (item, 0.0))[1]
            fused[key] = (item, prior + 1.0 / (k + rank))
    return [item for item, _ in sorted(fused.values(), key=lambda pair: pair[1], reverse=True)]
