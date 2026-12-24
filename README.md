# AudioBook-Python

A command-line utility that extracts selectable text from a PDF and converts it to speech using Google Text-to-Speech (gTTS).

## Setup

```bash
python -m venv .venv
# Activate the environment, then:
python -m pip install -r requirements.txt
```

## Usage

```bash
python main.py book.pdf
python main.py book.pdf --start-page 3 --end-page 12 --output chapter.mp3
python main.py book.pdf --language en --output audiobook.mp3
```

Page numbers are 1-based and the end page is inclusive. Scanned/image-only PDFs need OCR before this tool can extract text. gTTS requires an internet connection and sends the extracted text to Google's text-to-speech service; do not use it with confidential documents unless that processing is acceptable.

The script validates the file and page range and closes the PDF using a context manager.
