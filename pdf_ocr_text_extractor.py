"""
PDF OCR Text Extractor
======================
Requires:
- PyMuPDF (fitz) for text-based PDFs and image rendering
- Pillow and pytesseract for OCR (Tesseract must be installed using Homebrew - brew install tesseract)

The program prompts the user for a single PDF path or a folder for batch processing using either text-based or OCR processing, and saves extracted text files.
"""

from __future__ import annotations
import sys
from pathlib import Path
from typing import List

# Import PyMuPDF for PDF handling
try:
    import fitz  
except ImportError:
    print("Missing dependency: install PyMuPDF (pip install pymupdf)", file=sys.stderr)
    raise

# Extract text from text-based PDFs using PyMuPDF
def text_pdf(pdf_path: Path) -> str:
    doc = fitz.open(str(pdf_path))
    text_parts: List[str] = []
    for page in doc:
        page_text = page.get_text() or ""
        if page_text:
            text_parts.append(page_text)
    return "\n".join(text_parts).strip()

# Perform OCR on image-based PDFs using PyMuPDF rendering and pytesseract
def text_ocr(pdf_path: Path, dpi: int = 300) -> str:
    try:
        from PIL import Image
        import pytesseract
        import io
    except ImportError:
        print(
            "Missing OCR dependencies: install pillow and pytesseract "
            "(pip install pillow pytesseract)",
            file=sys.stderr,
        )
        raise

    doc = fitz.open(str(pdf_path))
    ocr_chunks = []

    # Set zoom level to simulate higher DPI rendering
    zoom = dpi / 72
    mat = fitz.Matrix(zoom, zoom)

    for index, page in enumerate(doc, start=1):
        # Render page to image
        pix = page.get_pixmap(matrix=mat)
        img_bytes = pix.tobytes("png")
        image = Image.open(io.BytesIO(img_bytes))

        # Run OCR on image
        text = pytesseract.image_to_string(image)
        ocr_chunks.append(f"[Page {index}]\n{text}")

    return "\n".join(ocr_chunks).strip()

# Get list of PDFs from a file or directory
def collect_pdfs(target: Path) -> List[Path]:
    if target.is_file() and target.suffix.lower() == ".pdf":
        return [target]
    if target.is_dir():
        return sorted(p for p in target.glob("*.pdf") if p.is_file())
    return []

# Save extracted text to a .txt file next to original PDF
def save_output(pdf_path: Path, text: str, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / f"{pdf_path.stem}.txt"
    output_file.write_text(text or "", encoding="utf-8")
    return output_file

# Choose extraction method (text or OCR) and save result
def process_pdf(pdf_path: Path, output_dir: Path) -> str:
    print(f"\nProcessing: {pdf_path.name}")
    text_content = text_pdf(pdf_path)
    method_used = "text-extraction"

    # Fallback to OCR if no text was extracted
    if not text_content:
        method_used = "ocr"
        text_content = text_ocr(pdf_path)

    output_file = save_output(pdf_path, text_content, output_dir)
    print(f" - Used: {method_used}")
    print(f" - Saved: {output_file}")
    return method_used

# Prompt user for a file or folder path
def prompt_for_path() -> Path:
    while True:
        user_input = (
            input(
                "Enter a PDF filename (e.g., example.pdf) or folder path for batch processing. Or enter null input to exit.\n"
                "- Use an absolute path (/Users/you/Documents/example.pdf) or a path relative to this script.\n"
                "Path: "
            )
            .strip()
            .strip('"')
            .strip("'")
        )
        if not user_input:
            print("No input provided. Exiting.")
            sys.exit(0)

        path = Path(user_input).expanduser().resolve()
        if path.exists():
            return path

        print(f"Path not found: {user_input}\nPlease try again, or enter null input to exit.\n")

# Prompt user to choose output directory
def prompt_for_output_dir(default_dir: Path) -> Path:
    user_input = input(
        f"Where should extracted text files be saved? [Enter for {default_dir}]: "
    ).strip()
    if not user_input:
        return default_dir
    return Path(user_input).expanduser().resolve()

# Main program
def main() -> None:
    print("Welcome to the PDF OCR Text Extractor")
    print("----------------------")
    while True:
        target = prompt_for_path()
        pdfs = collect_pdfs(target)
        if pdfs:
            break
        print("No PDF files found at the provided path. Please try again.\n")

    default_output = target.parent if target.is_file() else target
    output_dir = prompt_for_output_dir(default_output)

    # Process each PDF individually
    for pdf_path in pdfs:
        try:
            process_pdf(pdf_path, output_dir)
        except Exception as exc:
            print(f"Failed to process {pdf_path.name}: {exc}", file=sys.stderr)

    print("\nDone.")

# Run the main program
if __name__ == "__main__":
    main()
