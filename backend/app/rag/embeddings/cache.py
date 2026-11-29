import hashlib


def cache_key(model_version: str, text: str) -> str:
    return hashlib.sha256(f"{model_version}\0{text}".encode("utf-8")).hexdigest()
