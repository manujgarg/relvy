import React, { useState } from "react";

function NDJSONUpload() {
  const [file, setFile] = useState(null);
  const [message, setMessage] = useState("");

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
  };

  const handleUpload = async () => {
    if (!file) {
      setMessage("Please select a file first.");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await fetch("http://localhost:8000/upload/", {
        method: "POST",
        body: formData,
      });
      const data = await res.json();
      setMessage(data.message);
    } catch (err) {
      console.error(err);
      setMessage("Upload failed.");
    }
  };

  return (
    <div style={{ textAlign: "center", marginTop: "30px" }}>
      <h2>Upload NDJSON File</h2>
      <input type="file" accept=".ndjson" onChange={handleFileChange} />
      <br />
      <button onClick={handleUpload} style={{ marginTop: "10px" }}>
        Upload
      </button>
      <p>{message}</p>
    </div>
  );
}

export default NDJSONUpload;
