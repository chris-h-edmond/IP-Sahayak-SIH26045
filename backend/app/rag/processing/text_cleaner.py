import unicodedata


def clean_text(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    return "\n".join(line.rstrip() for line in text.replace("\x00", "").splitlines()).strip()
