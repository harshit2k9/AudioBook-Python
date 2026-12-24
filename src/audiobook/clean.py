from __future__ import annotations

import re


def clean_text(text: str) -> str:
    """Normalize extracted PDF text for speech synthesis."""
    # Join words split across a line break with a hyphen.
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)
    # Replace remaining newlines with spaces.
    text = text.replace("\r", "\n")
    text = re.sub(r"\n+", " ", text)
    # Collapse runs of whitespace.
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def chunk_text(text: str, max_chars: int = 4000) -> list[str]:
    """Split text into chunks no longer than max_chars, preferring sentence ends."""
    text = text.strip()
    if not text:
        return []
    if len(text) <= max_chars:
        return [text]

    # Split into sentences.
    sentences = re.split(r"(?<=[.!?])\s+", text)
    chunks: list[str] = []
    current = ""
    for sentence in sentences:
        if not sentence:
            continue
        if len(sentence) > max_chars:
            # Flush current, then hard-split the long sentence.
            if current:
                chunks.append(current.strip())
                current = ""
            for i in range(0, len(sentence), max_chars):
                part = sentence[i : i + max_chars].strip()
                if part:
                    chunks.append(part)
            continue
        if current and len(current) + 1 + len(sentence) > max_chars:
            chunks.append(current.strip())
            current = sentence
        else:
            current = (current + " " + sentence).strip() if current else sentence
    if current.strip():
        chunks.append(current.strip())
    return chunks
