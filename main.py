from __future__ import annotations

import argparse
from pathlib import Path

import pdfplumber
from gtts import gTTS


def extract_pdf_text(pdf_path: Path, start_page: int, end_page: int | None) -> str:
    if not pdf_path.is_file():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    with pdfplumber.open(pdf_path) as pdf:
        total_pages = len(pdf.pages)
        if total_pages == 0:
            raise ValueError("The PDF contains no pages.")
        start = max(1, start_page)
        end = min(end_page or total_pages, total_pages)
        if start > end:
            raise ValueError(f"Invalid page range: {start}-{end} (PDF has {total_pages} pages).")
        parts = []
        for page_number in range(start - 1, end):
            page_text = pdf.pages[page_number].extract_text()
            if page_text:
                parts.append(page_text.strip())
    text = "\n\n".join(parts).strip()
    if not text:
        raise ValueError("No extractable text was found. Scanned PDFs need OCR first.")
    return text


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert text in a PDF into an MP3 audiobook.")
    parser.add_argument("pdf", type=Path, help="Path to the input PDF")
    parser.add_argument("-o", "--output", type=Path, default=Path("audiobook.mp3"))
    parser.add_argument("--start-page", type=int, default=1, help="First page (1-based)")
    parser.add_argument("--end-page", type=int, help="Last page, inclusive; defaults to the final page")
    parser.add_argument("--language", default="en", help="gTTS language code (default: en)")
    args = parser.parse_args()

    text = extract_pdf_text(args.pdf, args.start_page, args.end_page)
    gTTS(text=text, lang=args.language).save(str(args.output))
    print(f"Saved audiobook to {args.output}")


if __name__ == "__main__":
    main()
