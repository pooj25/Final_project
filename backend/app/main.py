from pathlib import Path

import os

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from .schemas import PredictionRequest, PredictionResponse
from .services.detector import MODEL_VERSION, predict_news
from .services.media_extractor import extract_text_from_media


PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_ROOT = PROJECT_ROOT / "frontend"


app = FastAPI(
    title="Enhanced Fake News Detection API",
    description="DeBERTa-v3 style fake news detection with AI-generated news identification.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "model_version": MODEL_VERSION}


@app.get("/", include_in_schema=False)
def frontend() -> FileResponse:
    return FileResponse(FRONTEND_ROOT / "index.html")


@app.get("/src/{file_path:path}", include_in_schema=False)
def frontend_asset(file_path: str) -> FileResponse:
    asset = (FRONTEND_ROOT / "src" / file_path).resolve()
    src_root = (FRONTEND_ROOT / "src").resolve()
    if src_root not in asset.parents or not asset.is_file():
        raise HTTPException(status_code=404, detail="Frontend asset not found")
    return FileResponse(asset)


@app.post("/predict")
def predict(payload: PredictionRequest) -> dict:
    prediction = predict_news(payload.title, payload.article, payload.comments)
    return legacy_result(prediction.to_dict())


def legacy_result(result: dict) -> dict:
    """Expose the response names used by the original portal UI as well."""
    return {
        **result,
        "is_fake": result["fake_news_label"] == "Fake",
        "is_ai_generated": result["ai_origin_label"] == "AI-generated",
        "fake_confidence": result["fake_news_confidence"],
        "ai_confidence": result["ai_origin_confidence"],
        "summary": "Multilingual DeBERTa + sentiment analysis completed.",
        "indicators": result["explanation"],
    }


@app.post("/predict-upload")
async def predict_upload(
    file: UploadFile = File(...),
    title: str = Form(default=""),
    comments: str = Form(default=""),
) -> dict:
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    try:
        article, extraction_method = extract_text_from_media(file.filename or "", content)
        if len(article) < 20:
            raise ValueError("No readable news text was found. Use a clearer image/video or paste the article text.")
        comment_list = [line.strip() for line in comments.splitlines() if line.strip()]
        result = legacy_result(predict_news(title, article, comment_list).to_dict())
        result["extracted_preview"] = article[:500] + ("..." if len(article) > 500 else "")
        result["extracted_text"] = article
        result["extraction_method"] = extraction_method
        return result
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/predict-file")
async def predict_file(
    file: UploadFile = File(...),
    title: str = Form(default="Uploaded Document Analysis"),
) -> dict:
    """Compatibility endpoint used by the original Upload & Analyze portal."""
    content = await file.read()
    filename = file.filename or ""
    if filename.lower().endswith(".pdf"):
        try:
            import fitz

            document = fitz.open(stream=content, filetype="pdf")
            article = "\n".join(page.get_text() for page in document).strip()
            document.close()
            method = "PDF text extraction"
        except ImportError as exc:
            raise HTTPException(status_code=500, detail="PDF support requires PyMuPDF.") from exc
    else:
        try:
            article, method = extract_text_from_media(filename, content)
        except (ValueError, RuntimeError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
    if len(article) < 20:
        raise HTTPException(status_code=400, detail="No readable news text was found in this file.")
    result = legacy_result(predict_news(title, article, []).to_dict())
    result["extracted_preview"] = article[:500] + ("..." if len(article) > 500 else "")
    return result


@app.post("/chat")
def chat(payload: dict) -> dict:
    query = str(payload.get("query", "")).strip().lower()
    if "how to use" in query or "portal" in query:
        response = "LOGIN: Enter any username and password.\nUPLOAD: Paste article text or upload a PDF/image/video.\nANALYZE: Click Run Detection Analysis.\nRESULTS: Open Analytics to view confidence scores, graphs, and indicators."
    elif "what is fake" in query:
        response = "Fake news is misleading or false information presented as news. Check the source, evidence, date, and supporting reports before sharing."
    elif "ai" in query:
        response = "The AI-origin module checks generated-writing patterns, repetition, generic phrases, and sentence structure."
    else:
        response = "I can explain portal usage, fake-news indicators, AI-origin detection, sentiment analysis, and upload testing."
    return {"response": response, "confidence": 0.9, "suggestions": ["How to use this portal?", "What is fake news?", "How does AI detection work?"]}
