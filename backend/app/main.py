from pathlib import Path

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


@app.post("/predict", response_model=PredictionResponse)
def predict(payload: PredictionRequest) -> dict:
    prediction = predict_news(payload.title, payload.article, payload.comments)
    return prediction.to_dict()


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
        result = predict_news(title, article, comment_list).to_dict()
        result["extracted_text"] = article
        result["extraction_method"] = extraction_method
        return result
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
