import re
from PyPDF2 import PdfReader
from pdfminer.high_level import extract_text as pm_extract_text

def _normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    text = "".join(ch for ch in text if (ch == "\n" or 32 <= ord(ch) <= 0x10FFFF))
    text = "\n".join(line.strip() for line in text.splitlines())
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip()

def extract_text_from_pdf(path: str, max_pages: int = None) -> str:
    try:
        reader = PdfReader(path)
        text_parts = []
        num_pages = len(reader.pages)
        pages_to_read = num_pages if not max_pages else min(max_pages, num_pages)
        for i in range(pages_to_read):
            page = reader.pages[i]
            try:
                p_text = page.extract_text() or ""
            except Exception:
                p_text = ""
            text_parts.append(p_text)
        combined = "\n".join(text_parts).strip()
        if combined:
            return _normalize_text(combined)
    except Exception:
        pass

    try:
        full = pm_extract_text(path)
        return _normalize_text(full if full else "")
    except Exception as e:
        raise RuntimeError(f"Extracción fallida: {e}")

