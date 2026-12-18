# Enhanced Fake News Detection using DeBERTa-v3

Final-year project implementation for:

**Enhanced Fake News Detection using DeBERTa-v3 with AI-Generated News Identification**

The system analyzes a news article and optional user comments, then returns:

- Fake or real news prediction
- Human-written or AI-generated prediction
- Confidence scores
- Sentiment summary from user comments
- Explainable indicators used for the decision
- Unicode multilingual input, including English, Hindi, Tamil, Malayalam,
  Kannada, Telugu, and Bengali examples

## Architecture

```text
Input News Article + User Comments
        |
        v
DeBERTa-v3 Text Understanding Module
        |
        v
Robust Sentiment Analysis for Comments
        |
        v
AI-generated News Detection Module
        |
        v
Final Classifier: Fake/Real + Human/AI + Confidence
```

This repository includes a deterministic fallback model so the project runs offline. The code is also structured so you can plug in trained Hugging Face DeBERTa-v3 and RoBERTa sentiment models later.

## Project Structure

```text
backend/
  app/
    main.py              FastAPI API
    schemas.py           Request/response models
    services/detector.py Core prediction pipeline
  demo_server.py         Zero-install demo API using Python stdlib
  requirements.txt       Python dependencies for FastAPI version
frontend/
  index.html             React dashboard
  src/app.jsx            Main React app
  src/styles.css         UI styling
sample_data/
  examples.json          Test inputs for demo and viva
tests/
  test_detector.py       Unit tests for the pipeline
start_backend.ps1        Run FastAPI backend
start_demo_server.ps1    Run zero-install demo backend
```

## Quick Start

### Option 1: Zero-install demo server

Use this if Python packages such as FastAPI are not installed yet.

```powershell
.\start_demo_server.ps1
```

Then open:

```text
http://127.0.0.1:8000
```

If port 8000 is already busy:

```powershell
$env:DEMO_PORT=8001; .\start_demo_server.ps1
```

### Option 2: FastAPI backend

Install dependencies:

```powershell
pip install -r backend/requirements.txt
```

Run the backend:

```powershell
.\start_backend.ps1
```

API docs:

```text
http://127.0.0.1:8000/docs
```

### Image and video testing

Install the Python dependencies, then install Tesseract OCR on Windows. Add
the `eng`, `hin`, `tam`, `mal`, `kan`, `tel`, and `ben` language data files to
Tesseract for the corresponding OCR languages. Start the FastAPI backend with
`start_backend.ps1`, open the frontend, choose an image or video, and click
`Analyze News`. Images are read with OCR; videos are sampled at three points
and their visible text is read with OCR.

Frontend:

```text
http://127.0.0.1:8000
```

## API

### Health Check

```http
GET /health
```

### Predict

```http
POST /predict
Content-Type: application/json

{
  "title": "Example headline",
  "article": "Full news text...",
  "comments": ["Comment one", "Comment two"]
}
```

## Model Notes

The current implementation uses an explainable local scoring pipeline:

- Linguistic and credibility signals for fake/real classification
- Burstiness, repetition, hedge phrases, and generic wording for AI-generated detection
- Lexicon-weighted sentiment scoring for comments
- Unicode-aware tokenization so non-Latin scripts are processed correctly

The demo includes common fake-news, credibility, AI-writing, and sentiment
signals for several Indian languages. For production-level support across all
languages, use a multilingual fine-tuned model such as XLM-RoBERTa and train
it with labeled fake/real and human/AI articles for each target language.

For production-level results, replace the fallback scorer with trained models:

- `microsoft/deberta-v3-base` or fine-tuned DeBERTa-v3 for fake news detection
- `cardiffnlp/twitter-roberta-base-sentiment-latest` or a fine-tuned RoBERTa sentiment model for comments

Suggested datasets:

- LIAR
- FakeNewsNet
- ISOT Fake News Dataset
- Human-written and AI-generated article pairs for AI-origin classification

## Viva Explanation

DeBERTa-v3 extracts deep contextual features from the news article. Robust sentiment analysis processes user comments and identifies public opinion patterns. The AI-generated news detection module checks whether the article has machine-like writing signals. The final classifier combines article credibility, comment sentiment, and AI-origin features to produce fake/real and human/AI predictions with confidence scores.
