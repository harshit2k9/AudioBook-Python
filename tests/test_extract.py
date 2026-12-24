import pytest

from audiobook.extract import extract_pages, extract_pdf_text


def test_missing_file(make_pdf_fixture):
    with pytest.raises(FileNotFoundError):
        extract_pdf_text("/no/such/file.pdf")


def test_extract_pages(make_pdf_fixture):
    pdf = make_pdf_fixture(["Hello world", "Second page"])
    pages = extract_pages(pdf, 1, 2)
    assert len(pages) == 2
    assert "Hello world" in pages[0]
    assert "Second page" in pages[1]


def test_page_range(make_pdf_fixture):
    pdf = make_pdf_fixture(["A", "B", "C"])
    text = extract_pdf_text(pdf, start_page=2, end_page=3)
    assert "B" in text and "C" in text
    assert "A" not in text


def test_invalid_range(make_pdf_fixture):
    pdf = make_pdf_fixture(["A"])
    with pytest.raises(ValueError):
        extract_pdf_text(pdf, start_page=5, end_page=6)


def test_empty_pdf_text(make_pdf_fixture):
    pdf = make_pdf_fixture(["", ""])
    # pages with empty text become ""
    with pytest.raises(ValueError):
        extract_pdf_text(pdf, 1, 2)
