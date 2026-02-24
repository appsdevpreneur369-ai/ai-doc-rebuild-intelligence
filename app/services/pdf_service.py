import os
from  pdf2docx import Converter
import uuid

UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"

def convert_pdf_to_docx(pdf_path: str) -> str:
    file_id = str(uuid.uuid4())
    output_path = os.path.join(OUTPUT_DIR, f"{file_id}.docx")

    cv = Converter(pdf_path)
    cv.convert(output_path, start=0, end=None)
    cv.close()

    return output_path

