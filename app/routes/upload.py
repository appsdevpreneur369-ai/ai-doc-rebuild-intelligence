import time
from fastapi import APIRouter, UploadFile, File, Form
from pathlib import Path
import shutil

from app.services.section_aggregator import SectionAggregator
from app.layout_extractor import PDFLayoutExtractor
from app.services.block_cluster_engine import BlockClusterEngine
from app.services.llm_classifier import LLMClassifier
from app.intelligence.jd_matcher import JDMatcher
from app.intelligence.resume_feedback_engine import ResumeFeedbackEngine

router = APIRouter()

UPLOAD_DIR = Path("uploaded_docs")
UPLOAD_DIR.mkdir(exist_ok=True)


# ---------------------------------------------------
# 🔹 BASIC UPLOAD (Resume Only)
# ---------------------------------------------------
@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    total_start = time.time()

    file_path = UPLOAD_DIR / file.filename

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    structured_document, block_count = process_resume(file_path)

    total_end = time.time()

    return {
        "message": "File processed successfully",
        "processing_time_seconds": round(total_end - total_start, 2),
        "blocks_count": block_count,
        "structured_document": structured_document
    }


# ---------------------------------------------------
# 🔹 ANALYZE + MATCH + FEEDBACK
# ---------------------------------------------------
@router.post("/analyze-and-match")
async def analyze_and_match(
    file: UploadFile = File(...),
    job_description: str = Form(...)
):

    total_start = time.time()

    file_path = UPLOAD_DIR / file.filename

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # 🔥 Process Resume
    structured_document, block_count = process_resume(file_path)

    # 🔥 JD Matching
    jd_result = JDMatcher.match(structured_document, job_description)

    # 🔥 Resume Feedback
    feedback = ResumeFeedbackEngine.generate_feedback(
        structured_document,
        jd_result
    )

    total_end = time.time()

    return {
        "processing_time_seconds": round(total_end - total_start, 2),
        "blocks_count": block_count,
        "structured_document": structured_document,
        "jd_match": jd_result,
        "resume_feedback": feedback   # ✅ FIXED
    }


# ---------------------------------------------------
# 🔹 SHARED RESUME PROCESSING LOGIC
# ---------------------------------------------------
def process_resume(file_path: Path):

    total_start = time.time()

    # Layout extraction
    layout_start = time.time()
    extractor = PDFLayoutExtractor(str(file_path))
    layout_data = extractor.extract()
    print(f"Layout Extraction Time: {time.time() - layout_start:.2f} seconds")

    # Block clustering
    cluster_start = time.time()
    cluster_engine = BlockClusterEngine(layout_data)
    blocks = cluster_engine.build_blocks()
    print(f"Block Clustering Time: {time.time() - cluster_start:.2f} seconds")

    # LLM classification
    llm_start = time.time()
    classifier = LLMClassifier(model_name="phi3")
    semantic_output = classifier.classify_blocks(blocks)
    print(f"LLM Classification Time: {time.time() - llm_start:.2f} seconds")

    # Section aggregation
    aggregator = SectionAggregator()
    structured_document = aggregator.aggregate(semantic_output)

    print(f"Total Resume Processing Time: {time.time() - total_start:.2f} seconds")

    return structured_document, len(blocks)