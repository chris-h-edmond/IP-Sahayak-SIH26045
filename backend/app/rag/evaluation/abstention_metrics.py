def abstention_accuracy(must_abstain: list[bool], did_abstain: list[bool]) -> float | None:
    if len(must_abstain) != len(did_abstain) or not must_abstain:
        return None
    return sum(expected == actual for expected, actual in zip(must_abstain, did_abstain)) / len(must_abstain)
