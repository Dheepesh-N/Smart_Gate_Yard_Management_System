
import cv2
import os
from ultralytics import YOLO

# Load YOLO model
model = YOLO("models/license_plate.pt")


def detect_plate(image_path):

    img = cv2.imread(image_path)

    if img is None:
        raise ValueError("Image not found: " + image_path)

    # YOLO detection
    results = model(img)

    os.makedirs("data/processed", exist_ok=True)

    cropped_path = "data/processed/cropped_plate.png"

    for result in results:

        for box in result.boxes:

            x1, y1, x2, y2 = map(
                int, box.xyxy[0].tolist()
            )

            # Keep coordinates within image boundaries
            h, w = img.shape[:2]

            x1 = max(0, x1)
            y1 = max(0, y1)
            x2 = min(w, x2)
            y2 = min(h, y2)

            cropped = img[y1:y2, x1:x2]

            if cropped.size == 0:
                continue

            cv2.imwrite(cropped_path, cropped)

            print("Plate detected and cropped!")

            return cropped_path

    raise ValueError("Number plate not detected")
