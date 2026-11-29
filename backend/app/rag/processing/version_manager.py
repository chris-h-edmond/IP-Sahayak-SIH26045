def choose_preferred_version(status: str | None) -> int:
    """Rank verified current sources ahead of unverified or historical material."""
    return {"VERIFIED": 3, "PARTIALLY_VERIFIED": 2, "UNVERIFIED": 1, "HISTORICAL": 0}.get((status or "UNVERIFIED").upper(), 1)
