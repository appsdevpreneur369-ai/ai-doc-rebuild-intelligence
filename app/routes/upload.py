import time
from fastapi import APIRouter, UploadFile, File
from pathlib import Path
import shutil
from app.services.section_aggregator import SectionAggregator
from app.layout_extractor import PDFLayoutExtractor
from app.services.block_cluster_engine import BlockClusterEngine
from app.services.llm_classifier import LLMClassifier

router = APIRouter()

UPLOAD_DIR = Path("uploaded_docs")
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    total_start = time.time()

    file_path = UPLOAD_DIR / file.filename

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Layout extraction
    layout_start = time.time()
    extractor = PDFLayoutExtractor(str(file_path))
    layout_data = extractor.extract()
    layout_end = time.time()
    print(f"Layout Extraction Time: {layout_end - layout_start:.2f} seconds")

    # Block clustering
    cluster_start = time.time()
    cluster_engine = BlockClusterEngine(layout_data)
    blocks = cluster_engine.build_blocks()
    cluster_end = time.time()
    print(f"Block Clustering Time: {cluster_end - cluster_start:.2f} seconds")

    # LLM classification
    llm_start = time.time()
    classifier = LLMClassifier(model_name="phi3")
    semantic_output = classifier.classify_blocks(blocks)
    llm_end = time.time()
    print(f"LLM Classification Time: {llm_end - llm_start:.2f} seconds")

    total_end = time.time()
    print(f"Total Endpoint Time: {total_end - total_start:.2f} seconds")
    aggregator = SectionAggregator()
    structured_document = aggregator.aggregate(semantic_output)
    return {
        "message": "File processed successfully",
        "blocks_count": len(blocks),
        "structured_document": structured_document
    }