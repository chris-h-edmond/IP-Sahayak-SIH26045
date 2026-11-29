import re


def validate_citation_markers(answer: str, citations: list[dict]) -> bool:
    used = set(re.findall(r"\[(C\d+)\]", answer))
    allowed = {citation["citation_id"] for citation in citations}
    return bool(used) and used <= allowed
