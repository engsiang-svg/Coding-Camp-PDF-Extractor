PDF OCR Text Extractor
======================

Simple script that extracts text from PDFs. It tries fast text extraction first (PyMuPDF). If no text is found (image-only PDFs), it renders pages and runs OCR (pytesseract + Pillow), then writes a `.txt` file per PDF.

Setup
-----
- Python 3.10+ recommended.
- Install system Tesseract (for OCR): `brew install tesseract`
- Install Python dependences (PyMUPDF, Pillow, pytesseract)

Usage
-----
1. Run the script: `python pdf_ocr_text_extractor.py`
2. Enter either:
   - A single PDF path, or
   - A folder; all `*.pdf` files inside will be processed.
3. Choose where to save the extracted `.txt` files (defaults to the same location as the PDFs).