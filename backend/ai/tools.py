import pymupdf
from fastapi import HTTPException


def extract_pdf(file):
    data = file.file.read(5_000_001)
    if len(data) > 5_000_000:
        raise HTTPException(413, "Choose a PDF under 5 MB.")
    if not data.startswith(b"%PDF-"):
        raise HTTPException(400, "Choose a PDF file.")
    try:
        with pymupdf.open(stream=data, filetype="pdf") as pdf:
            if pdf.needs_pass or len(pdf) > 10:
                raise HTTPException(400, "Use up to 10 unlocked pages.")
            pages = [page.get_text() for page in pdf]
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(400, "Cannot open PDF.") from error

    text = "\f".join(pages)
    if not text.strip():
        raise HTTPException(400, "Use a PDF with selectable text.")
    if len(text) > 80000:
        raise HTTPException(400, "Too much text in this PDF.")
    return data, text
