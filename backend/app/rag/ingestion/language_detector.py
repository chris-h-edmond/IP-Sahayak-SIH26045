import re


def detect_language(text: str) -> str:
    if re.search(r"[\u0900-\u097f]", text):
        return "HINDI"
    latin = sum(ch.isascii() and ch.isalpha() for ch in text)
    return "ENGLISH" if latin else "UNKNOWN"
