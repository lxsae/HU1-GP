import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pdf_service import extract_text_from_pdf, _normalize_text

def create_simple_pdf(path, text="Hola mundo"):
    from reportlab.pdfgen import canvas
    c = canvas.Canvas(path)
    c.drawString(100, 750, text)
    c.save()

def test_normalize_text_basic():
    s = "Linea 1\r\n\r\nLinea 2   \n\n\n"
    norm = _normalize_text(s)
    assert "Linea 1" in norm
    assert "Linea 2" in norm
    assert "\n\n" in norm  # mantiene separación de párrafos

def test_normalize_text_special_chars():
    s = "Texto con\t tabulaciones y  espacios  "
    norm = _normalize_text(s)
    assert "\t" not in norm
    assert "  " not in norm  # espacios múltiples reducidos

def test_extract_simple_pdf(tmp_path):
    p = tmp_path / "simple.pdf"
    create_simple_pdf(str(p), text="Este es un PDF de prueba.")
    text = extract_text_from_pdf(str(p))
    assert isinstance(text, str)
    assert "Este es un PDF" in text

def test_extract_empty_pdf(tmp_path):
    p = tmp_path / "empty.pdf"
    create_simple_pdf(str(p), text="")
    text = extract_text_from_pdf(str(p))
    assert text == "" or text == "\n" or text.strip() == ""
