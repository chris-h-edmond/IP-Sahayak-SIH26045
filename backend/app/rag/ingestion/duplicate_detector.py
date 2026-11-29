from collections import defaultdict
from .scanner import ScannedFile


def exact_duplicate_groups(files: list[ScannedFile]) -> list[list[ScannedFile]]:
    grouped: dict[str, list[ScannedFile]] = defaultdict(list)
    for item in files:
        grouped[item.sha256].append(item)
    return [items for items in grouped.values() if len(items) > 1]
