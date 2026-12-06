
import os
import time

from src.vision.plate_detector import detect_plate
from src.vision.image_processor import preprocess_plate
from src.vision.plate_ocr import read_plate
from src.vision.plate_validation import (
    normalize_plate,
    validate_plate,
    should_review_plate,
)


def run_plate_pipeline(image_path, confidence_threshold=0.80):

    total_start = time.perf_counter()
    stage_times = {}

    try:
        # 1. Plate detection
        print("\n[1] Detecting number plate...")
        start = time.perf_counter()

        cropped_path = detect_plate(image_path)

        stage_times["detection"] = (
            time.perf_counter() - start
        ) * 1000

        if not cropped_path:
            raise ValueError(
                "Number plate detection did not return a cropped image."
            )

        print("Cropped image:", cropped_path)

        # 2. Image preprocessing
        print("\n[2] Enhancing plate image...")
        start = time.perf_counter()

        os.makedirs("data/processed", exist_ok=True)
        enhanced_path = os.path.join(
            "data", "processed", "enhanced_plate.png"
        )

        preprocess_plate(cropped_path, enhanced_path)

        stage_times["preprocessing"] = (
            time.perf_counter() - start
        ) * 1000

        print("Enhanced image:", enhanced_path)

        # 3. OCR
        print("\n[3] Reading plate text...")
        start = time.perf_counter()

        ocr_result = read_plate(enhanced_path) or {}

        stage_times["ocr"] = (
            time.perf_counter() - start
        ) * 1000

        if not isinstance(ocr_result, dict):
            raise TypeError(
                "read_plate() must return a dictionary."
            )

        raw_plate_number = ocr_result.get("plate_number") or ""
        raw_confidence = ocr_result.get("confidence", 0.0)
        confidence = float(raw_confidence or 0.0)

        # 4. Normalization
        print("\n[4] Normalizing OCR text...")
        start = time.perf_counter()

        plate_number = normalize_plate(raw_plate_number)

        stage_times["normalization"] = (
            time.perf_counter() - start
        ) * 1000

        # 5. Validation
        print("\n[5] Validating registration number...")
        start = time.perf_counter()

        is_valid = validate_plate(plate_number)

        stage_times["validation"] = (
            time.perf_counter() - start
        ) * 1000

        # 6. Confidence review
        print("\n[6] Checking OCR confidence...")
        start = time.perf_counter()

        needs_review = should_review_plate(
            confidence=confidence,
            is_valid=is_valid,
            threshold=confidence_threshold
        )

        stage_times["review_check"] = (
            time.perf_counter() - start
        ) * 1000

        if not plate_number:
            status = "No Plate Text Detected"
        elif needs_review:
            status = "Needs Verification"
        else:
            status = "Accepted"

        total_time = (
            time.perf_counter() - total_start
        ) * 1000

        result = {
            "plate_number": plate_number,
            "raw_ocr_text": raw_plate_number,
            "confidence": confidence,
            "is_valid": is_valid,
            "needs_review": needs_review,
            "status": status,
            "cropped_image": cropped_path,
            "enhanced_image": enhanced_path,
            "stage_times_ms": stage_times,
            "total_time_ms": round(total_time, 2),
        }

        print("\n========== SMARTGATE RESULT ==========")
        print("Plate Number :", plate_number or "Not detected")
        print("Confidence   :", confidence)
        print("Valid        :", is_valid)
        print("Needs Review :", needs_review)
        print("Status       :", status)

        print("\n========== EXECUTION TIME ==========")

        for stage, duration in stage_times.items():
            print(f"{stage:<18}: {duration:.2f} ms")

        print("------------------------------------")
        print(f"Total Pipeline  : {total_time:.2f} ms")
        print(f"Total Seconds   : {total_time / 1000:.2f} sec")
        print("====================================")

        return result

    except Exception as e:

        total_time = (
            time.perf_counter() - total_start
        ) * 1000

        print("\nPipeline Error:", str(e))
        print(f"Time before error: {total_time:.2f} ms")

        return {
            "error": str(e),
            "plate_number": "",
            "confidence": 0.0,
            "is_valid": False,
            "needs_review": True,
            "status": "Pipeline Error",
            "stage_times_ms": stage_times,
            "total_time_ms": round(total_time, 2),
        }


if __name__ == "__main__":
    image_path = "data/input/truck_2.png"
    run_plate_pipeline(image_path)
