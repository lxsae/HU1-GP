import React, { useRef, useState } from "react";
import axios from "axios";

export default function PdfUploader({ uploadUrl = "/upload" }) {
  const inputRef = useRef(null);
  const [dragOver, setDragOver] = useState(false);
  const [progress, setProgress] = useState(0);
  const [status, setStatus] = useState("idle"); // idle | uploading | done | error
  const [message, setMessage] = useState("");
  const [tempPath, setTempPath] = useState(null);
  const [preview, setPreview] = useState("");
  const [fullText, setFullText] = useState("");

  const MAX_FILE_MB = 20;
  const MAX_FILE_BYTES = MAX_FILE_MB * 1024 * 1024;

  function reset() {
    setProgress(0);
    setStatus("idle");
    setMessage("");
    setTempPath(null);
    setPreview("");
    setFullText("");
  }

  function handleFiles(files) {
    if (!files || files.length === 0) return;
    const file = files[0];

    if (file.type !== "application/pdf" && !file.name.toLowerCase().endsWith(".pdf")) {
      setMessage("Solo se aceptan archivos PDF.");
      setStatus("error");
      return;
    }
    if (file.size > MAX_FILE_BYTES) {
      setMessage(`El archivo excede el límite de ${MAX_FILE_MB} MB.`);
      setStatus("error");
      return;
    }

    uploadFile(file);
  }

  function uploadFile(file) {
    const formData = new FormData();
    formData.append("file", file);

    setStatus("uploading");
    setMessage("Subiendo...");
    setProgress(0);

    axios.post(uploadUrl, formData, {
      headers: { "Content-Type": "multipart/form-data" },
      onUploadProgress: (evt) => {
        if (!evt.total) return;
        const pct = Math.round((evt.loaded * 100) / evt.total);
        setProgress(pct);
      },
      timeout: 120000
    })
    .then(res => {
      setStatus("done");
      setMessage("Subida completada ✅");
      setTempPath(res.data.temp_path);
      setPreview(res.data.preview || "");
    })
    .catch(err => {
      setStatus("error");
      const msg = err.response?.data?.detail || err.message || "Error en la subida.";
      setMessage(`Error: ${msg}`);
    });
  }

  async function handleExtract() {
    if (!tempPath) return;
    setMessage("Extrayendo texto completo...");
    try {
      const res = await axios.post("http://localhost:8000/extract", { temp_path: tempPath });
      setFullText(res.data.text);
      setMessage("Texto completo extraído ✅");
    } catch (err) {
      const msg = err.response?.data?.detail || err.message;
      setMessage(`Error: ${msg}`);
    }
  }

  return (
    <div style={{ maxWidth: 720, margin: "0 auto" }}>
      {/* Zona de arrastre */}
      <div
        onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onDrop={(e) => { e.preventDefault(); setDragOver(false); handleFiles(e.dataTransfer.files); }}
        style={{
          border: `2px dashed ${dragOver ? "#4a90e2" : "#ccc"}`,
          borderRadius: 12,
          padding: 28,
          textAlign: "center",
          cursor: "pointer",
          background: dragOver ? "#f5fbff" : "#fff"
        }}
        onClick={() => inputRef.current.click()}
        role="button"
        aria-label="Subir PDF"
      >
        <input
          ref={inputRef}
          type="file"
          accept="application/pdf"
          style={{ display: "none" }}
          onChange={(e) => handleFiles(e.target.files)}
        />
        <div style={{ fontSize: 18, marginBottom: 8 }}>Arrastra y suelta tu PDF aquí</div>
        <div style={{ fontSize: 13, color: "#666" }}>o haz clic para seleccionar un archivo</div>
      </div>

      {/* Barra de progreso */}
      <div style={{ marginTop: 16 }}>
        <div style={{ height: 12, background: "#eee", borderRadius: 6, overflow: "hidden" }}>
          <div
            style={{
              width: `${progress}%`,
              height: "100%",
              transition: "width 200ms linear",
              background: status === "done" ? "#2ecc71" : "#4a90e2"
            }}
          />
        </div>
        <div style={{
          marginTop: 8,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center"
        }}>
          <div style={{ fontSize: 13 }}>
            {status === "uploading" ? `Subiendo... ${progress}%` : message || "Esperando archivo"}
          </div>
          <div>
            {status === "error" && <button onClick={reset} style={{ marginLeft: 8 }}>Reintentar</button>}
          </div>
        </div>
      </div>

      {/* Vista previa */}
      {preview && (
        <div style={{
          marginTop: 20,
          padding: 16,
          background: "#f9f9f9",
          borderRadius: 8,
          whiteSpace: "pre-wrap"
        }}>
          <strong>Vista previa:</strong>
          <p>{preview}</p>
        </div>
      )}

      {/* Botón de extracción */}
      {tempPath && (
        <div style={{ marginTop: 16, textAlign: "center" }}>
          <button onClick={handleExtract} style={{
            background: "#4a90e2",
            color: "white",
            padding: "10px 18px",
            border: "none",
            borderRadius: 8,
            cursor: "pointer",
            fontSize: 15
          }}>
            Extraer texto completo
          </button>
        </div>
      )}

      {/* Texto completo */}
      {fullText && (
        <div style={{
          marginTop: 24,
          padding: 16,
          background: "#eef6ff",
          borderRadius: 8,
          whiteSpace: "pre-wrap"
        }}>
          <strong>Texto completo extraído:</strong>
          <p>{fullText}</p>
        </div>
      )}
    </div>
  );
}
