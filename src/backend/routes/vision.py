
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, UploadFile, File, HTTPException

from src.vision.plate_pipeline import run_plate_pipeline


router = APIRouter(
    prefix="/vision",
    tags=["Computer Vision"]
)

INPUT_DIR = Path("data/input")
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


@router.post("/predict")
def predict_plate(file: UploadFile = File(...)):
    """
    Upload a truck image and recognize its registration number.
    """

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="No filename provided"
        )

    extension = Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported image format. Upload JPG, JPEG, PNG or WEBP."
        )

    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Uploaded file must be an image"
        )

    INPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Generate a unique filename to avoid overwriting uploads.
    safe_filename = f"{uuid4().hex}{extension}"
    image_path = INPUT_DIR / safe_filename

    try:
        image_bytes = file.file.read(MAX_FILE_SIZE + 1)

        if not image_bytes:
            raise HTTPException(
                status_code=400,
                detail="Uploaded image is empty"
            )

        if len(image_bytes) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Image size must not exceed 10 MB"
            )

        # Save uploaded truck image.
        image_path.write_bytes(image_bytes)

        # Invoke the existing YOLO + PaddleOCR pipeline.
        result = run_plate_pipeline(str(image_path))

        if not isinstance(result, dict):
            raise HTTPException(
                status_code=500,
                detail="Invalid response from plate recognition pipeline"
            )

        # Your pipeline returns an error dictionary on failure.
        if result.get("error") or result.get("status") == "Pipeline Error":
            raise HTTPException(
                status_code=422,
                detail={
                    "message": "Unable to process the uploaded image",
                    "error": result.get("error", "Unknown pipeline error")
                }
            )

        return {
            "filename": file.filename,
            "registration_number": result.get("plate_number", ""),
            "raw_ocr_text": result.get("raw_ocr_text", ""),
            "confidence": result.get("confidence", 0.0),
            "is_valid": result.get("is_valid", False),
            "review_required": result.get("needs_review", True),
            "status": result.get("status", "Needs Verification")
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Image processing failed: {str(error)}"
        )

    finally:
        # Remove the temporary uploaded truck image.
        if image_path.exists():
            image_path.unlink()

        file.file.close()
