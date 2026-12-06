
import cv2
import os
from pathlib import Path
from ultralytics import YOLO


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = PROJECT_ROOT / "models" / "license_plate.pt"

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


# --------------------------------------------------
# 2. LOAD YOLO MODEL ONLY ONCE
# --------------------------------------------------

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"YOLO model not found: {MODEL_PATH}"
    )

model = YOLO(str(MODEL_PATH))

print("SmartGate YOLO plate detector loaded!")


# --------------------------------------------------
# 3. DETECT PLATE FROM AN OPENCV FRAME
# --------------------------------------------------

def detect_plate_from_frame(frame):

    if frame is None:
        raise ValueError("Received an empty video frame")

    # Run YOLO detection
    results = model.predict(
        source=frame,
        imgsz=416,
        conf=0.35,
        device="cpu",
        verbose=False
    )

    best_detection = None

    # Find the detection with the highest confidence
    for result in results:

        for box in result.boxes:

            confidence = float(box.conf[0])

            x1, y1, x2, y2 = map(
                int,
                box.xyxy[0].tolist()
            )

            height, width = frame.shape[:2]

            # Keep coordinates inside the frame
            x1 = max(0, x1)
            y1 = max(0, y1)
            x2 = min(width, x2)
            y2 = min(height, y2)

            cropped = frame[y1:y2, x1:x2]

            if cropped.size == 0:
                continue

            if (
                best_detection is None
                or confidence > best_detection["confidence"]
            ):

                best_detection = {
                    "detected": True,
                    "bbox": (x1, y1, x2, y2),
                    "confidence": confidence,
                    "crop": cropped.copy()
                }

    if best_detection is None:

        return {
            "detected": False,
            "bbox": None,
            "confidence": 0.0,
            "crop": None
        }

    return best_detection


# --------------------------------------------------
# 4. EXISTING IMAGE DETECTION FUNCTION
#    PRESERVED FOR BACKWARD COMPATIBILITY
# --------------------------------------------------

def detect_plate(image_path):

    img = cv2.imread(str(image_path))

    if img is None:
        raise ValueError(
            "Image not found: " + str(image_path)
        )

    detection = detect_plate_from_frame(img)

    if not detection["detected"]:
        raise ValueError("Number plate not detected")

    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    cropped_path = PROCESSED_DIR / "cropped_plate.png"

    cv2.imwrite(
        str(cropped_path),
        detection["crop"]
    )

    print("Plate detected and cropped!")

    return str(cropped_path)
