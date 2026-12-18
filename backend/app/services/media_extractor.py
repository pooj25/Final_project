from __future__ import annotations

import io
from pathlib import Path


IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm"}
PREFERRED_OCR_LANGUAGES = ("eng", "hin", "tam", "mal", "kan", "tel", "ben")


def extract_text_from_media(filename: str, content: bytes) -> tuple[str, str]:
    """Extract visible text from an image or sampled video frames."""
    extension = Path(filename or "").suffix.lower()
    if extension in IMAGE_EXTENSIONS:
        return extract_image_text(content), "image OCR"
    if extension in VIDEO_EXTENSIONS:
        return extract_video_text(content), "video frame OCR"
    raise ValueError("Unsupported file type. Upload PNG, JPG, WEBP, MP4, MOV, AVI, MKV, or WEBM.")


def extract_image_text(content: bytes) -> str:
    try:
        from PIL import Image
        import pytesseract

        image = Image.open(io.BytesIO(content))
        return _ocr(image, pytesseract).strip()
    except ImportError as exc:
        raise RuntimeError("Image OCR dependencies are missing. Run: pip install -r backend/requirements.txt") from exc
    except Exception as exc:
        raise RuntimeError(
            "Image OCR failed. Install Tesseract OCR and its Hindi/Tamil language data, then try again."
        ) from exc


def extract_video_text(content: bytes) -> str:
    temporary_path = None
    try:
        import cv2
        import pytesseract

        temporary_path = Path(__file__).resolve().parent.parent.parent / "_uploaded_video.tmp"
        temporary_path.write_bytes(content)
        capture = cv2.VideoCapture(str(temporary_path))
        frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        fps = float(capture.get(cv2.CAP_PROP_FPS) or 1.0)
        duration = frame_count / max(fps, 1.0)
        sample_times = [0.0, duration / 2.0, max(duration - 0.5, 0.0)]
        extracted: list[str] = []

        for timestamp in dict.fromkeys(sample_times):
            capture.set(cv2.CAP_PROP_POS_MSEC, timestamp * 1000)
            ok, frame = capture.read()
            if ok:
                text = _ocr(frame, pytesseract).strip()
                if text:
                    extracted.append(text)
        capture.release()
        return "\n".join(dict.fromkeys(extracted)).strip()
    except ImportError as exc:
        raise RuntimeError("Video OCR dependencies are missing. Run: pip install -r backend/requirements.txt") from exc
    except Exception as exc:
        raise RuntimeError("Video processing failed. Check that the video file is valid and Tesseract is installed.") from exc
    finally:
        if temporary_path:
            temporary_path.unlink(missing_ok=True)


def _ocr(image, pytesseract) -> str:
    """Use every installed preferred language and gracefully fall back to English."""
    try:
        installed = set(pytesseract.get_languages(config=""))
    except Exception:
        installed = set()
    selected = [language for language in PREFERRED_OCR_LANGUAGES if language in installed]
    language_config = "+".join(selected) or "eng"
    return pytesseract.image_to_string(image, lang=language_config)
