import os
import uuid

UPLOAD_DIR = "uploads"

def save_uploaded_file(file) -> str:
    file_id = str(uuid.uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{file_id}.pdf")

    with open(file_path, "wb") as buffer:
        buffer.write(file.file.read())

    return file_path
