from __future__ import annotations

from pathlib import Path

import pdfplumber


def extract_pages(
    pdf_path: Path | str,
    start_page: int = 1,
    end_page: int | None = None,
) -> list[str]:
    """Return a list of extracted text strings, one per selected page."""
    path = Path(pdf_path)
    if not path.is_file():
        raise FileNotFoundError(f"PDF file not found: {path}")

    with pdfplumber.open(path) as pdf:
        total_pages = len(pdf.pages)
        if total_pages == 0:
            raise ValueError("The PDF contains no pages.")
        start = max(1, start_page)
        end = min(end_page or total_pages, total_pages)
        if start > end:
            raise ValueError(f"Invalid page range: {start}-{end} (PDF has {total_pages} pages).")
        pages: list[str] = []
        for page_number in range(start - 1, end):
            page_text = pdf.pages[page_number].extract_text()
            if page_text:
                pages.append(page_text.strip())
            else:
                pages.append("")
    return pages


def extract_pdf_text(
    pdf_path: Path | str,
    start_page: int = 1,
    end_page: int | None = None,
) -> str:
    """Extract text from a PDF and return it as a single string."""
    pages = extract_pages(pdf_path, start_page, end_page)
    text = "\n\n".join(p for p in pages if p).strip()
    if not text:
        raise ValueError("No extractable text was found. Scanned PDFs need OCR first.")
    return text


def ocr_pdf_pages(
    pdf_path: Path | str,
    start_page: int = 1,
    end_page: int | None = None,
    dpi: int = 200,
) -> list[str]:
    """OCR a (possibly scanned) PDF. Requires the 'ocr' extra."""
    try:
        import pytesseract
        from pdf2image import convert_from_path
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise ImportError(
            "OCR support requires the 'ocr' extra: pip install 'audiobook-python[ocr]'"
        ) from exc

    path = Path(pdf_path)
    if not path.is_file():
        raise FileNotFoundError(f"PDF file not found: {path}")

    with pdfplumber.open(path) as pdf:
        total_pages = len(pdf.pages)
        if total_pages == 0:
            raise ValueError("The PDF contains no pages.")
        start = max(1, start_page)
        end = min(end_page or total_pages, total_pages)
        if start > end:
            raise ValueError(f"Invalid page range: {start}-{end} (PDF has {total_pages} pages).")

    images = convert_from_path(str(path), dpi=dpi, first_page=start, last_page=end)
    return [pytesseract.image_to_string(img) for img in images]
