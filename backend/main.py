import os
import tempfile
import uuid
import re
from pathlib import Path
from pydantic import BaseModel
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from PyPDF2 import PdfReader
from pdfminer.high_level import extract_text as pm_extract_text

load_dotenv()

# Configuración
MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", "50"))
MAX_FILE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
TEMP_DIR = Path(os.getenv("TEMP_DIR", "/tmp/pdf_uploads"))
TEMP_DIR.mkdir(parents=True, exist_ok=True)

# Almacenamiento temporal
TEMP_TEXT_STORAGE = {}

# App
app = FastAPI(title="PDF Upload & Extractor")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------------
# Función de normalización de texto
# -------------------------------
def normalize_text(text: str) -> str:
    if not text:
        return ""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    text = "".join(ch for ch in text if (ch == "\n" or 32 <= ord(ch) <= 0x10FFFF))
    text = "\n".join(line.strip() for line in text.splitlines())
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip()

# -------------------------------
# Función de extracción de texto
# -------------------------------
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
            return normalize_text(combined)
    except Exception:
        pass

    try:
        full = pm_extract_text(path)
        return normalize_text(full if full else "")
    except Exception as e:
        raise RuntimeError(f"Extracción fallida: {e}")

# -------------------------------
# Endpoint: Subir PDF
# -------------------------------
@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if file.content_type != "application/pdf" and not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Tipo de archivo no permitido. Solo PDF.")

    temp_file = tempfile.NamedTemporaryFile(delete=False, dir=TEMP_DIR, suffix=".pdf")
    bytes_written = 0
    try:
        while True:
            chunk = await file.read(1024 * 1024)
            if not chunk:
                break
            bytes_written += len(chunk)
            if bytes_written > MAX_FILE_BYTES:
                temp_file.close()
                os.unlink(temp_file.name)
                raise HTTPException(status_code=413, detail=f"Archivo excede el límite de {MAX_FILE_SIZE_MB} MB.")
            temp_file.write(chunk)
        temp_file.flush()
        temp_file.close()
    except Exception as e:
        if os.path.exists(temp_file.name):
            os.unlink(temp_file.name)
        raise HTTPException(status_code=500, detail=f"Error guardando archivo: {str(e)}")

    try:
        text_preview = extract_text_from_pdf(temp_file.name, max_pages=3)
    except Exception as e:
        os.unlink(temp_file.name)
        raise HTTPException(status_code=400, detail=f"PDF inválido o corrupto: {str(e)}")

    # Crear file_id único y almacenar temporalmente
    file_id = str(uuid.uuid4())
    TEMP_TEXT_STORAGE[file_id] = {
        "temp_path": temp_file.name,
        "text": text_preview
    }

    return JSONResponse(status_code=200, content={
        "message": "Archivo recibido y validado.",
        "file_id": file_id,
        "preview": text_preview[:2000]
    })

# -------------------------------
# Endpoint: Extraer texto completo
# -------------------------------
class ExtractRequest(BaseModel):
    file_id: str

@app.post("/extract")
async def extract_full(request: ExtractRequest):
    file_id = request.file_id
    if file_id not in TEMP_TEXT_STORAGE:
        raise HTTPException(status_code=404, detail="Archivo temporal no encontrado.")

    temp_path = TEMP_TEXT_STORAGE[file_id]["temp_path"]
    try:
        full_text = extract_text_from_pdf(temp_path)
        TEMP_TEXT_STORAGE[file_id]["text"] = full_text
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error extrayendo texto: {str(e)}")

    return {"text": full_text}

# -------------------------------
# Endpoint: Limpiar archivo y texto temporal
# -------------------------------
class CleanupRequest(BaseModel):
    file_id: str

@app.post("/cleanup")
async def cleanup_path(request: CleanupRequest):
    file_id = request.file_id
    if file_id in TEMP_TEXT_STORAGE:
        temp_path = TEMP_TEXT_STORAGE[file_id]["temp_path"]
        try:
            if os.path.exists(temp_path):
                os.unlink(temp_path)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"No se pudo eliminar: {str(e)}")
        # Limpiar almacenamiento temporal
        del TEMP_TEXT_STORAGE[file_id]

    return {"message": "Archivo y texto temporal eliminados si existían."}
