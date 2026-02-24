from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from app.util.file_handler import save_uploaded_file
from app.services.pdf_service import convert_pdf_to_docx
import os

router = APIRouter(prefix="/convert", tags=["Conversion"])


@router.post("/pdf-to-docx")
async def pdf_to_docx(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files allowed")

    # Save file
    pdf_path = save_uploaded_file(file)

    # Convert file
    output_path = convert_pdf_to_docx(pdf_path)

    return FileResponse(
        path=output_path,
        filename="converted.docx",
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
