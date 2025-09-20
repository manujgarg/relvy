import React, { useState, useEffect } from "react";
import NDJSONUpload from "./NDJSONUpload";
import LogAnalyser from "./LogAnalyser";

function App() {
  const [backendMessage, setBackendMessage] = useState("");

  useEffect(() => {
    fetch("http://localhost:8000/")
      .then((res) => res.json())
      .then((data) => setBackendMessage(data.message))
      .catch(console.error);
  }, []);

  return (
      <div style={styles.appContainer}>
          <div style={styles.card}>
              <h1>Hello World from React</h1>
              <p>Backend says: {backendMessage}</p>
              <NDJSONUpload />
              <LogAnalyser />
          </div>
      </div>
  );
}

const styles = {
  appContainer: {
    display: "flex",
    justifyContent: "center",
    alignItems: "center",
    minHeight: "100vh",
    backgroundColor: "#f0f2f5",
    fontFamily: "Arial, sans-serif",
  },
  card: {
    backgroundColor: "#fff",
    padding: "40px",
    borderRadius: "12px",
    boxShadow: "0 4px 12px rgba(0,0,0,0.1)",
    maxWidth: "500px",
    width: "100%",
  },
  heading: {
    textAlign: "center",
    color: "#333",
    marginBottom: "30px",
  },
};

export default App;