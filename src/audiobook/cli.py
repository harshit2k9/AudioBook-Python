from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .clean import clean_text
from .extract import extract_pdf_text, ocr_pdf_pages
from .tts import synthesize


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="audiobook",
        description="Convert text in a PDF into an MP3 audiobook.",
    )
    parser.add_argument("pdf", type=Path, help="Path to the input PDF")
    parser.add_argument("-o", "--output", type=Path, default=Path("audiobook.mp3"))
    parser.add_argument("--start-page", type=int, default=1, help="First page (1-based)")
    parser.add_argument("--end-page", type=int, help="Last page, inclusive; defaults to final page")
    parser.add_argument("--language", default="en", help="gTTS language code (default: en)")
    parser.add_argument("--slow", action="store_true", help="Use slower speech")
    parser.add_argument("--ocr", action="store_true", help="OCR scanned pages (requires ocr extra)")
    parser.add_argument("--force", action="store_true", help="Overwrite output if it exists")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.output.exists() and not args.force:
        print(f"Output already exists: {args.output}. Use --force to overwrite.", file=sys.stderr)
        return 1

    try:
        if args.ocr:
            pages = ocr_pdf_pages(args.pdf, args.start_page, args.end_page)
            text = "\n\n".join(p for p in pages if p).strip()
            if not text:
                raise ValueError("OCR produced no text.")
        else:
            try:
                text = extract_pdf_text(args.pdf, args.start_page, args.end_page)
            except ValueError as exc:
                if "No extractable text" in str(exc):
                    try:
                        pages = ocr_pdf_pages(args.pdf, args.start_page, args.end_page)
                    except ImportError:
                        raise exc
                    text = "\n\n".join(p for p in pages if p).strip()
                    if not text:
                        raise ValueError("OCR produced no text.")
                else:
                    raise
    except (FileNotFoundError, ValueError, ImportError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    text = clean_text(text)
    if not text:
        print("Error: no text to synthesize.", file=sys.stderr)
        return 1

    def progress(done: int, total: int) -> None:
        print(f"Synthesizing chunk {done}/{total}...", file=sys.stderr)

    try:
        synthesize(text, args.output, lang=args.language, slow=args.slow, on_progress=progress)
    except Exception as exc:  # noqa: BLE001
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Saved audiobook to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
