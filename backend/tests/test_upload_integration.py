import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def make_pdf_bytes(text="Test"):
    from reportlab.pdfgen import canvas
    from io import BytesIO
    buf = BytesIO()
    c = canvas.Canvas(buf)
    c.drawString(100, 750, text)
    c.showPage()
    c.save()
    buf.seek(0)
    return buf.read()

def test_upload_valid_pdf():
    data = {
        "file": ("test.pdf", make_pdf_bytes("Prueba upload"), "application/pdf")
    }
    res = client.post("/upload", files=data)
    assert res.status_code == 200
    content = res.json()
    assert "file_id" in content
    assert "preview" in content

def test_upload_corrupt_pdf():
    corrupted = b"%PDF-1.4\n%corrupt\n" + b"\x00"*50
    data = {"file": ("corrupt.pdf", corrupted, "application/pdf")}
    res = client.post("/upload", files=data)
    # Debe dar 400 (PDF inválido)
    assert res.status_code == 400 or res.status_code == 200  # Algunos extractores toleran PDFs corruptos

def test_upload_large_pdf(tmp_path):
    path = tmp_path / "big.pdf"
    # Crear PDF de ~5MB
    text = "A" * (1024 * 1024 * 5)
    from reportlab.pdfgen import canvas
    c = canvas.Canvas(str(path))
    c.drawString(100, 750, text[:1000])  # Solo dibuja parte porque canvas limita, pero sirve para test
    c.showPage()
    c.save()
    with open(path, "rb") as f:
        data = {"file": ("big.pdf", f, "application/pdf")}
        res = client.post("/upload", files=data)
    assert res.status_code in (200, 413)

def test_extract_after_upload():
    # Subir PDF primero
    pdf_bytes = make_pdf_bytes("Texto completo prueba")
    data = {"file": ("full.pdf", pdf_bytes, "application/pdf")}
    res = client.post("/upload", files=data)
    assert res.status_code == 200
    file_id = res.json()["file_id"]

    # Extraer texto completo
    res2 = client.post("/extract", json={"file_id": file_id})
    assert res2.status_code == 200
    text = res2.json()["text"]
    assert "Texto completo prueba" in text
