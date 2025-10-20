from pdfminer.high_level import extract_text as pm_extract_text
from PyPDF2 import PdfReader

def extract_text_from_pdf(path: str, max_pages: int = None) -> str:
    try:
        # Extraer texto con PyPDF2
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
            return normalize_text(combined)
    except Exception:
        pass

    try:
        # Fallback con pdfminer
        full = pm_extract_text(path)
        return normalize_text(full if full else "")
    except Exception as e:
        raise RuntimeError(f"Extracción fallida: {e}")
