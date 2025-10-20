# PDF HU1 - Upload & Extraction (Repository)

Repositorio de ejemplo para la Historia de Usuario 1: subir PDFs, validarlos, almacenar temporalmente y extraer texto.

## Estructura

- frontend/: pequeño cliente React (Vite) con componente drag & drop.
- backend/: FastAPI con endpoints /upload, /extract, /cleanup.
- backend/tests/: pytest tests (unit + integration).

## Cómo usar

### Backend

```
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install reportlab pytest  # dev deps
uvicorn main:app --reload --port 8000
```

### Frontend

```
cd frontend
npm install
npm run start
```

### Tests

Desde `backend/`:

```
pytest -q
```

## Notas

- .env.example con settings base.
- En producción añadir antivirus, autenticación, y soporte OCR para PDFs escaneados.
