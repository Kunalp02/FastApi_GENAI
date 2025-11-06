# backend/utils/pdf_utils.py
from PyPDF2 import PdfReader

def extract_text_from_pdf(path: str) -> str:
    try:
        reader = PdfReader(path)
        text = []
        for page in reader.pages:
            page_text = page.extract_text() or ""
            text.append(page_text)
        return "\n".join(text)
    except Exception as e:
        return ""
