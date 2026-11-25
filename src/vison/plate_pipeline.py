import os

from src.vision.plate_detector import detect_plate
from src.vision.image_processor import preprocess_plate
from src.vision.plate_ocr import read_plate
from src.vision.plate_validation import (
    normalize_plate,
    validate_plate,
    should_review_plate,
)


def run_plate_pipeline(image_path, confidence_threshold=0.80):
    """
    Run the complete number-plate pipeline:
    detection -> preprocessing -> OCR -> normalization -> validation
    -> confidence-based review.

    OCR confidence is expected to be between 0.0 and 1.0
    (the usual EasyOCR confidence format).
    """

    try:
        # Step 1: Detect and crop the number plate
        print("\n[1] Detecting number plate...")

        cropped_path = detect_plate(image_path)

        if not cropped_path:
            raise ValueError("Number plate detection did not return a cropped image.")

        print("Cropped image:", cropped_path)

        # Step 2: Preprocess the cropped plate
        print("\n[2] Enhancing plate image...")

        os.makedirs("data/processed", exist_ok=True)
        enhanced_path = os.path.join(
            "data",
            "processed",
            "enhanced_plate.png"
        )

        preprocess_plate(cropped_path, enhanced_path)

        print("Enhanced image:", enhanced_path)

        # Step 3: Read text using OCR
        print("\n[3] Reading plate text...")

        ocr_result = read_plate(enhanced_path) or {}

        if not isinstance(ocr_result, dict):
            raise TypeError("read_plate() must return a dictionary.")

        raw_plate_number = ocr_result.get("plate_number") or ""

        raw_confidence = ocr_result.get("confidence", 0.0)
        confidence = float(raw_confidence or 0.0)

        # Step 4: Normalize OCR text
        print("\n[4] Normalizing OCR text...")

        plate_number = normalize_plate(raw_plate_number)

        # Step 5: Validate registration number
        print("\n[5] Validating registration number...")

        is_valid = validate_plate(plate_number)

        # Step 6: Decide whether manual review is needed
        print("\n[6] Checking OCR confidence...")

        needs_review = should_review_plate(
            confidence=confidence,
            is_valid=is_valid,
            threshold=confidence_threshold
        )

        if not plate_number:
            status = "No Plate Text Detected"
        elif needs_review:
            status = "Needs Verification"
        else:
            status = "Accepted"

        # Step 7: Return final result
        result = {
            "plate_number": plate_number,
            "raw_ocr_text": raw_plate_number,
            "confidence": confidence,
            "is_valid": is_valid,
            "needs_review": needs_review,
            "status": status,
            "cropped_image": cropped_path,
            "enhanced_image": enhanced_path,
        }

        print("\n========== SMARTGATE RESULT ==========")
        print("Plate Number :", plate_number or "Not detected")
        print("Confidence   :", confidence)
        print("Valid        :", is_valid)
        print("Needs Review :", needs_review)
        print("Status       :", status)
        print("======================================")

        return result

    except Exception as e:
        print("\nPipeline Error:", str(e))

        return {
            "error": str(e),
            "plate_number": "",
            "confidence": 0.0,
            "is_valid": False,
            "needs_review": True,
            "status": "Pipeline Error",
        }


if __name__ == "__main__":
    image_path = "data/input/truck_2.png"
    run_plate_pipeline(image_path)
