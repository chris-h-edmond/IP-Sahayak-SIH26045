from dataclasses import dataclass
import re
from collections.abc import Callable

from app.rag.processing.section_parser import split_provisions


@dataclass
class TextChunk:
    text: str
    provision: str | None
    page_start: int | None
    page_end: int | None
    chunk_index: int
    token_count: int


def _rough_tokens(text: str) -> int:
    """Fallback estimate for helper use; ingestion passes the embedding tokenizer."""
    return len(re.findall(r"\w+|[^\w\s]", text, flags=re.UNICODE))


def chunk_pages(
    pages: list[tuple[int, str]],
    target_tokens: int = 350,
    max_tokens: int = 480,
    overlap_tokens: int = 80,
    token_counter: Callable[[str], int] | None = None,
) -> list[TextChunk]:
    """Split at provision, paragraph, sentence, then word boundaries.

    Pass a model tokenizer for exact counts. The fallback counter is only an
    estimate and is intended for unit-level/manual use, not final ingestion.
    """
    count = token_counter or _rough_tokens
    output: list[TextChunk] = []
    pending: list[tuple[str, int]] = []
    current_provision: str | None = None
    overlap_only = False

    def value_and_count() -> tuple[str, int]:
        value = "\n\n".join(text for text, _ in pending).strip()
        return value, count("passage: " + value) if token_counter and value else count(value)

    def flush() -> tuple[str, int | None, int | None]:
        nonlocal pending, overlap_only
        value, token_count = value_and_count()
        if value:
            pages_used = [page for _, page in pending]
            output.append(TextChunk(value, current_provision, min(pages_used), max(pages_used), len(output), token_count))
        pages_used = [page for _, page in pending]
        start = min(pages_used) if pages_used else None
        end = max(pages_used) if pages_used else None
        pending = []
        overlap_only = False
        return value, start, end

    def tail_overlap(text: str) -> str:
        words = text.split()
        tail: list[str] = []
        for word in reversed(words):
            candidate = " ".join([word, *tail])
            check = "passage: " + candidate if token_counter else candidate
            if count(check) > overlap_tokens:
                break
            tail.insert(0, word)
        return " ".join(tail)

    def split_long_word(word: str) -> list[str]:
        """Split OCR runs with no whitespace so the embedding model cannot truncate them."""
        fragments: list[str] = []
        remaining = word
        while remaining:
            low, high = 1, len(remaining)
            best = 0
            while low <= high:
                middle = (low + high) // 2
                if (count("passage: " + remaining[:middle]) if token_counter else count(remaining[:middle])) <= max_tokens:
                    best = middle
                    low = middle + 1
                else:
                    high = middle - 1
            if best == 0:
                raise ValueError("A single character exceeds the configured chunk maximum")
            fragments.append(remaining[:best])
            remaining = remaining[best:]
        return fragments

    def add_piece(piece: str, page_number: int) -> None:
        nonlocal pending, overlap_only
        piece = piece.strip()
        if not piece:
            return
        current, _ = value_and_count()
        candidate = "\n\n".join(part for part in [current, piece] if part)
        candidate_count = count("passage: " + candidate) if token_counter else count(candidate)
        if pending and candidate_count > max_tokens:
            if overlap_only:
                pending = []
                overlap_only = False
            else:
                previous, _, _ = flush()
                overlap = tail_overlap(previous)
                overlap_candidate = "\n\n".join(part for part in (overlap, piece) if part)
                if overlap and (count("passage: " + overlap_candidate) if token_counter else count(overlap_candidate)) > max_tokens:
                    overlap = ""
                if overlap:
                    pending.append((overlap, page_number))
                    overlap_only = True
        if (count("passage: " + piece) if token_counter else count(piece)) > max_tokens:
            if overlap_only:
                pending.clear()
                overlap_only = False
            # Oversized paragraphs are split by sentence, then by words.
            sentences = re.split(r"(?<=[.!?।])\s+", piece)
            atoms: list[str] = []
            for sentence in sentences:
                if (count("passage: " + sentence) if token_counter else count(sentence)) <= max_tokens:
                    atoms.append(sentence)
                else:
                    words: list[str] = []
                    for word in sentence.split():
                        if (count("passage: " + word) if token_counter else count(word)) > max_tokens:
                            if words:
                                atoms.append(" ".join(words))
                                words = []
                            atoms.extend(split_long_word(word))
                            continue
                        proposal = " ".join([*words, word])
                        proposal_count = count("passage: " + proposal) if token_counter else count(proposal)
                        if words and proposal_count > max_tokens:
                            atoms.append(" ".join(words))
                            words = [word]
                        else:
                            words.append(word)
                    if words:
                        atoms.append(" ".join(words))
            if any((count("passage: " + atom) if token_counter else count(atom)) > max_tokens for atom in atoms):
                raise ValueError("A single token sequence exceeds the configured chunk maximum")
            for atom in atoms:
                add_piece(atom, page_number)
            return
        pending.append((piece, page_number))
        overlap_only = False
        _, current_count = value_and_count()
        if current_count >= target_tokens:
            previous, _, _ = flush()
            overlap = tail_overlap(previous)
            if overlap:
                pending.append((overlap, page_number))
                overlap_only = True

    for page_number, text in pages:
        for provision, block in split_provisions(text):
            if provision and current_provision != provision:
                flush()
                current_provision = provision
            paragraphs = [part.strip() for part in re.split(r"\n\s*\n", block) if part.strip()] or [block.strip()]
            for paragraph in paragraphs:
                add_piece(paragraph, page_number)
    flush()
    return output
