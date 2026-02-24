from fastapi import FastAPI
from app.routes import convert

app = FastAPI(title="AI Document Rebuild Intelligence - MVP")

app.include_router(convert.router)

@app.get("/")
def health_check():
    return {"status": "AI Document Rebuild Intelligence - MVP is running"}
