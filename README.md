# AudioBook-Python

A command-line tool that extracts text from a PDF and converts it to an MP3 audiobook using Google Text-to-Speech (gTTS).

## Install

```bash
pip install audiobook-python
```

For scanned PDFs, install the OCR extra:

```bash
pip install "audiobook-python[ocr]"
```

## Usage

```bash
audiobook book.pdf
audiobook book.pdf --start-page 3 --end-page 12 --output chapter.mp3
audiobook book.pdf --language en --output audiobook.mp3
audiobook book.pdf --ocr --output scanned.mp3
```

Page numbers are 1-based and the end page is inclusive. gTTS requires an internet connection and sends the extracted text to Google's text-to-speech service; do not use it with confidential documents unless that processing is acceptable.

## Docker

```bash
docker run --rm -v "$PWD:/data" ghcr.io/harshit2k9/audiobook-python:latest /data/book.pdf -o /data/audiobook.mp3
```

## Development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,ocr]"
ruff check .
ruff format --check .
pytest -q
```

## Notes

- Scanned/image-only PDFs need the `--ocr` flag (and the `ocr` extra).
- Output is not overwritten unless `--force` is passed.
