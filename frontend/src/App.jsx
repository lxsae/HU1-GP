import React from "react";
import PdfUploader from "./components/PdfUploader";

export default function App() {
  return (
    <div style={{ padding: 24, fontFamily: "Inter, system-ui, Arial" }}>
      <h1>Uploader PDF - HU1</h1>
      <PdfUploader uploadUrl="http://localhost:8000/upload" />
    </div>
  );
}
