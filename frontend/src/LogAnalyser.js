import React, { useState } from "react";

function LogAnalyser() {
  const [prompt, setPrompt] = useState("");
  const [logs, setLogs] = useState([]);     // always store an array
  const [loading, setLoading] = useState(false);

  const handleAnalyse = () => {
    if (!prompt.trim()) return;

    setLoading(true);
    setLogs([]);

    fetch(`http://localhost:8000/analyse?prompt=${encodeURIComponent(prompt)}`)
      .then((res) => res.json())
      .then((data) => {
        // Normalise whatever the backend sends into an array
        if (Array.isArray(data)) {
          setLogs(data);
        } else {
          // wrap the single object into an array
          setLogs([data]);
        }
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  };

  return (
    <div style={styles.container}>
      <h2>Log Analyser</h2>

      <div style={styles.inputRow}>
        <input
          type="text"
          placeholder="Type your prompt here"
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          style={styles.input}
        />
        <button onClick={handleAnalyse} style={styles.button}>
          {loading ? "Analysing..." : "Analyse"}
        </button>
      </div>

      <div style={styles.logsBox}>
        {logs.length > 0 ? (
          logs.map((log, idx) => (
            <pre key={idx} style={styles.logLine}>
              {typeof log === "string" ? log : JSON.stringify(log, null, 2)}
            </pre>
          ))
        ) : (
          <p style={{ color: "#888" }}>
            {loading ? "Fetching logs…" : "No logs yet"}
          </p>
        )}
      </div>
    </div>
  );
}

const styles = {
  container: {
    marginTop: "20px",
  },
  inputRow: {
    display: "flex",
    marginBottom: "10px",
  },
  input: {
    flex: 1,
    padding: "10px",
    marginRight: "10px",
    borderRadius: "6px",
    border: "1px solid #ccc",
  },
  button: {
    padding: "10px 16px",
    borderRadius: "6px",
    border: "none",
    backgroundColor: "#007bff",
    color: "#fff",
    cursor: "pointer",
  },
  logsBox: {
    maxHeight: "300px",
    overflowY: "auto",
    border: "1px solid #ddd",
    borderRadius: "6px",
    padding: "10px",
    backgroundColor: "#fafafa",
  },
  logLine: {
    margin: 0,
    whiteSpace: "pre-wrap",
    wordBreak: "break-word",
    fontFamily: "monospace",
    fontSize: "13px",
  },
};

export default LogAnalyser;
