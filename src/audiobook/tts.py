from __future__ import annotations

import os
import tempfile
import time
from collections.abc import Callable
from pathlib import Path

from gtts import gTTS
from pydub import AudioSegment

from .clean import chunk_text


def synthesize(
    text: str,
    output: Path | str,
    lang: str = "en",
    slow: bool = False,
    max_chars: int = 4000,
    retries: int = 3,
    on_progress: Callable[[int, int], None] | None = None,
) -> Path:
    """Convert text to an MP3 file using gTTS, chunking long input."""
    out_path = Path(output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    chunks = chunk_text(text, max_chars=max_chars)
    if not chunks:
        raise ValueError("Nothing to synthesize.")

    segments: list[AudioSegment] = []
    total = len(chunks)
    for index, chunk in enumerate(chunks, start=1):
        attempt = 0
        while True:
            tmp_path: str | None = None
            try:
                fd, tmp_path = tempfile.mkstemp(suffix=".mp3")
                os.close(fd)
                gTTS(text=chunk, lang=lang, slow=slow).save(tmp_path)
                segment = AudioSegment.from_mp3(tmp_path)
                segments.append(segment)
                break
            except Exception:
                attempt += 1
                if attempt >= retries:
                    raise
                time.sleep(min(2**attempt, 8))
            finally:
                if tmp_path and os.path.exists(tmp_path):
                    os.remove(tmp_path)
        if on_progress is not None:
            on_progress(index, total)

    combined = segments[0]
    for segment in segments[1:]:
        combined += segment
    combined.export(str(out_path), format="mp3")
    return out_path
