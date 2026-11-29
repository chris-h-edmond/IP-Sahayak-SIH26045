import re

PROVISION_RE = re.compile(r"(?im)^\s*((?:section|sec\.?|rule|article|regulation|chapter|part|अनुच्छेद|धारा|नियम)\s+[\w.()/-]+[^\n]{0,120})\s*$")


def split_provisions(text: str) -> list[tuple[str | None, str]]:
    matches = list(PROVISION_RE.finditer(text))
    if not matches:
        return [(None, text)] if text.strip() else []
    pieces: list[tuple[str | None, str]] = []
    if text[:matches[0].start()].strip():
        pieces.append((None, text[:matches[0].start()].strip()))
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        pieces.append((match.group(1).strip(), text[match.start():end].strip()))
    return pieces
