from fastapi import FastAPI
from app.routes import convert
from app.routes import upload

app = FastAPI(title="AI Document Rebuild Intelligence - MVP")

app.include_router(convert.router)
app.include_router(upload.router)

@app.get("/")
def health_check():
    return {"status": "AI Document Rebuild Intelligence - MVP is running"}
