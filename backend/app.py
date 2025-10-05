from fastapi import FastAPI, File, UploadFile, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import tempfile
import os

from extractor import extract_text_and_images, chunk_text
from processor import (
    get_document_category,
    summarize_by_category,
    is_manim_category,
    get_llm_video_code,
    run_manim_code_loop,
    get_doodle_script,
)
from video_gen import generate_video_from_text

app = FastAPI()
OLLAMA_MODEL = "llama3"

# ------------------ CORS ------------------
origins = ["http://localhost:3000"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------ Static Files ------------------
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# ------------------ Constants ------------------
MAX_PDF_SIZE_MB = 20
MAX_PDF_SIZE_BYTES = MAX_PDF_SIZE_MB * 1024 * 1024


# ------------------ Routes ------------------
@app.get("/")
async def root():
    return {"message": "PDF to Video Backend API"}


@app.post("/extract/")
async def extract_from_pdf(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")

    file_bytes = await file.read()
    if len(file_bytes) > MAX_PDF_SIZE_BYTES:
        raise HTTPException(
            status_code=413, 
            detail=f"File size exceeds {MAX_PDF_SIZE_MB} MB limit."
        )
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
        tmp_file.write(file_bytes)
        tmp_pdf_path = tmp_file.name

    try:
        try:
            raw_text, images = extract_text_and_images(tmp_pdf_path)
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"Failed to process PDF. The file may be corrupted. ({str(e)})"
            )

        category = get_document_category(raw_text, OLLAMA_MODEL)
        text_chunks = chunk_text(raw_text)

        all_keywords = []
        all_summaries = []
        for chunk in text_chunks:
            summary_json = summarize_by_category(chunk, category, OLLAMA_MODEL)
            all_keywords.extend(summary_json.get('keywords', []))
            all_summaries.append(summary_json.get('summary', ""))

        unique_keywords = list(dict.fromkeys([k.strip() for k in all_keywords if k.strip()]))
        compressed_summary = " ".join([s for s in all_summaries if s])

        code = get_llm_video_code(compressed_summary, category, OLLAMA_MODEL)
        video_path, final_code = run_manim_code_loop(code)

        result = {
            "category": category,
            "keywords": unique_keywords,
            "summary": compressed_summary,
            "images": images,
            "video_type": "manim",
            "video_path": video_path,
            "manim_code": final_code,
        }

        return JSONResponse(result)

    finally:
        if os.path.exists(tmp_pdf_path):
            os.remove(tmp_pdf_path)
