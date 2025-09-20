import json

from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware

from llm import LogAnalyzer
from sqlite import LogDatabase

app = FastAPI()
log_database = LogDatabase()
log_analyzer = LogAnalyzer(log_database)

# Allow all origins (for development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # you can restrict to your frontend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Hello World"}

@app.post("/upload")
async def upload_ndjson(file: UploadFile = File(...)):
    if not file.filename.endswith(".ndjson"):
        return {"message": "Please upload a .ndjson file."}

    count = 0
    for line_bytes in file.file:
        line = line_bytes.decode("utf-8").strip()
        if not line:
            continue
        data = json.loads(line)
        log_database.insert_log(data)
        count += 1

    return {"message": f"Processed {count} lines from {file.filename}"}

@app.get("/analyse")
async def analyse(prompt: str):
    return log_analyzer.analyse(prompt)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)