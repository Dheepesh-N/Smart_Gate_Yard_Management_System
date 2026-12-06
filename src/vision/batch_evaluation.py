
import csv
import cv2

from pathlib import Path
from ultralytics import YOLO
from src.vision.plate_ocr import read_plate


# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = BASE_DIR / "models" / "license_plate.pt"

DATA_YAML = BASE_DIR / "data" / "license_plate.yaml"

IMAGE_DIR = (
    BASE_DIR / "data" / "license_plate_dataset"
    / "images" / "val"
)

LABEL_DIR = (
    BASE_DIR / "data" / "license_plate_dataset"
    / "labels" / "val"
)

REPORT_DIR = BASE_DIR / "reports"

CROP_DIR = REPORT_DIR / "plate_crops"

PREDICTION_CSV = REPORT_DIR / "batch_predictions.csv"

METRICS_CSV = REPORT_DIR / "batch_evaluation.csv"


# Evaluation settings
IMAGE_SIZE = 416
BATCH_SIZE = 2
YOLO_CONFIDENCE = 0.25
IOU_THRESHOLD = 0.50

# Set False if you want to skip the separate mAP validation pass.
RUN_MAP_VALIDATION = True


# ==================================================
# 2. CHECK PROJECT FILES
# ==================================================

def check_files():

    required_files = [
        MODEL_PATH,
        DATA_YAML
    ]

    for file_path in required_files:

        if not file_path.exists():
            raise FileNotFoundError(
                f"Required file not found: {file_path}"
            )

    if not IMAGE_DIR.exists():
        raise FileNotFoundError(
            f"Image folder not found: {IMAGE_DIR}"
        )

    if not LABEL_DIR.exists():
        raise FileNotFoundError(
            f"Label folder not found: {LABEL_DIR}"
        )

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    CROP_DIR.mkdir(parents=True, exist_ok=True)


# ==================================================
# 3. LOAD YOLO GROUND-TRUTH LABELS
# ==================================================

def load_ground_truth(label_path, image_width, image_height):

    ground_truth_boxes = []

    if not label_path.exists():
        raise FileNotFoundError(
            f"Missing YOLO label file: {label_path}"
        )

    with open(label_path, "r") as file:

        for line_number, line in enumerate(file, start=1):

            values = line.strip().split()

            if not values:
                continue

            if len(values) != 5:
                raise ValueError(
                    f"Invalid YOLO label at {label_path}, "
                    f"line {line_number}"
                )

            class_id, xc, yc, width, height = map(
                float, values
            )

            if int(class_id) != 0:
                continue

            # Convert normalized coordinates to pixels
            x1 = (xc - width / 2) * image_width
            y1 = (yc - height / 2) * image_height

            x2 = (xc + width / 2) * image_width
            y2 = (yc + height / 2) * image_height

            ground_truth_boxes.append([
                x1, y1, x2, y2
            ])

    return ground_truth_boxes


# ==================================================
# 4. CALCULATE INTERSECTION OVER UNION
# ==================================================

def calculate_iou(box1, box2):

    x1 = max(box1[0], box2[0])
    y1 = max(box1[1], box2[1])

    x2 = min(box1[2], box2[2])
    y2 = min(box1[3], box2[3])

    intersection_width = max(0, x2 - x1)
    intersection_height = max(0, y2 - y1)

    intersection = (
        intersection_width * intersection_height
    )

    area1 = (
        max(0, box1[2] - box1[0])
        * max(0, box1[3] - box1[1])
    )

    area2 = (
        max(0, box2[2] - box2[0])
        * max(0, box2[3] - box2[1])
    )

    union = area1 + area2 - intersection

    if union <= 0:
        return 0.0

    return intersection / union


# ==================================================
# 5. MATCH YOLO PREDICTIONS WITH GROUND TRUTH
# ==================================================

def match_detections(predictions, ground_truth):

    matches = {}

    used_ground_truth = set()

    # Process highest-confidence predictions first
    sorted_indices = sorted(
        range(len(predictions)),
        key=lambda i: predictions[i]["confidence"],
        reverse=True
    )

    for prediction_index in sorted_indices:

        prediction_box = predictions[prediction_index]["bbox"]

        best_iou = 0.0
        best_gt_index = None

        for gt_index, gt_box in enumerate(ground_truth):

            if gt_index in used_ground_truth:
                continue

            iou = calculate_iou(
                prediction_box,
                gt_box
            )

            if iou > best_iou:

                best_iou = iou
                best_gt_index = gt_index

        if (
            best_gt_index is not None
            and best_iou >= IOU_THRESHOLD
        ):

            matches[prediction_index] = (
                best_gt_index,
                best_iou
            )

            used_ground_truth.add(best_gt_index)

    return matches, used_ground_truth


# ==================================================
# 6. RUN PADDLEOCR ON A DETECTED PLATE
# ==================================================

def recognize_plate(image, bbox, image_name, index):

    x1, y1, x2, y2 = map(int, bbox)

    margin_x = int((x2 - x1) * 0.05)
    margin_y = int((y2 - y1) * 0.10)

    x1 = max(0, x1 - margin_x)
    y1 = max(0, y1 - margin_y)

    x2 = min(image.shape[1], x2 + margin_x)
    y2 = min(image.shape[0], y2 + margin_y)

    crop = image[y1:y2, x1:x2]

    if crop.size == 0:
        return "", 0.0, "Invalid crop"

    crop_name = (
        f"{Path(image_name).stem}_plate_{index + 1}.png"
    )

    crop_path = CROP_DIR / crop_name

    cv2.imwrite(str(crop_path), crop)

    try:

        result = read_plate(str(crop_path))

        plate_text = result.get("plate_number", "")
        confidence = result.get("confidence", 0.0)

        status = (
            "OCR successful"
            if plate_text
            else "OCR failed"
        )

        return plate_text, float(confidence), status

    except Exception as error:

        print("OCR error:", image_name, error)

        return "", 0.0, "OCR error"


# ==================================================
# 7. PROCESS ALL VALIDATION IMAGES
# ==================================================

def run_batch_evaluation():

    check_files()

    print("\nLoading YOLO model...")

    model = YOLO(str(MODEL_PATH))

    image_files = sorted([
        path for path in IMAGE_DIR.iterdir()
        if path.suffix.lower() in {
            ".jpg", ".jpeg", ".png", ".bmp", ".webp"
        }
    ])

    if not image_files:
        raise ValueError("No validation images found.")

    print("Total validation images:", len(image_files))

    all_rows = []

    total_gt = 0
    total_predictions = 0

    true_positives = 0
    false_positives = 0
    false_negatives = 0

    ocr_success = 0
    ocr_attempts = 0

    # ----------------------------------------------
    # Process every image
    # ----------------------------------------------

    for image_number, image_path in enumerate(
        image_files, start=1
    ):

        print(
            f"\nProcessing {image_number}/{len(image_files)}: "
            f"{image_path.name}"
        )

        image = cv2.imread(str(image_path))

        if image is None:
            raise ValueError(
                f"Cannot read image: {image_path}"
            )

        height, width = image.shape[:2]

        label_path = LABEL_DIR / (
            image_path.stem + ".txt"
        )

        ground_truth = load_ground_truth(
            label_path,
            width,
            height
        )

        total_gt += len(ground_truth)

        # YOLO prediction
        result = model.predict(
            source=image,
            imgsz=IMAGE_SIZE,
            conf=YOLO_CONFIDENCE,
            device="cpu",
            verbose=False
        )[0]

        predictions = []

        if result.boxes is not None:

            for box in result.boxes:

                if int(box.cls[0].item()) != 0:
                    continue

                predictions.append({

                    "bbox": box.xyxy[0].tolist(),

                    "confidence": float(
                        box.conf[0].item()
                    )

                })

        total_predictions += len(predictions)

        matches, used_gt = match_detections(
            predictions,
            ground_truth
        )

        # ------------------------------------------
        # Save every YOLO prediction and OCR result
        # ------------------------------------------

        for prediction_index, prediction in enumerate(
            predictions
        ):

            bbox = prediction["bbox"]

            plate_text, ocr_confidence, ocr_status = (
                recognize_plate(
                    image,
                    bbox,
                    image_path.name,
                    prediction_index
                )
            )

            ocr_attempts += 1

            if plate_text:
                ocr_success += 1

            if prediction_index in matches:

                gt_index, iou = matches[prediction_index]

                detection_status = "TP"
                actual_bbox = ground_truth[gt_index]

                true_positives += 1

            else:

                detection_status = "FP"
                actual_bbox = ""
                iou = 0.0

                false_positives += 1

            all_rows.append({

                "image": image_path.name,

                "actual_bbox": actual_bbox,

                "predicted_bbox": bbox,

                "yolo_confidence": round(
                    prediction["confidence"], 4
                ),

                "predicted_plate": plate_text,

                "ocr_confidence": round(
                    ocr_confidence, 4
                ),

                "iou": round(iou, 4),

                "detection_status": detection_status,

                "ocr_status": ocr_status

            })

        # ------------------------------------------
        # Record missed ground-truth plates
        # ------------------------------------------

        for gt_index, gt_box in enumerate(ground_truth):

            if gt_index not in used_gt:

                false_negatives += 1

                all_rows.append({

                    "image": image_path.name,

                    "actual_bbox": gt_box,

                    "predicted_bbox": "",

                    "yolo_confidence": "",

                    "predicted_plate": "",

                    "ocr_confidence": "",

                    "iou": 0.0,

                    "detection_status": "FN",

                    "ocr_status": "Not attempted"

                })

        print(
            f"Ground truth: {len(ground_truth)} | "
            f"Predictions: {len(predictions)} | "
            f"Matched: {len(matches)}"
        )

        # Record images with neither a GT nor a prediction
        if not ground_truth and not predictions:

            all_rows.append({

                "image": image_path.name,
                "actual_bbox": "",
                "predicted_bbox": "",
                "yolo_confidence": "",
                "predicted_plate": "",
                "ocr_confidence": "",
                "iou": "",
                "detection_status": "No plate expected",
                "ocr_status": "Not attempted"

            })

    # ==================================================
    # 8. CALCULATE DETECTION METRICS
    # ==================================================

    precision = (
        true_positives / (true_positives + false_positives)
        if (true_positives + false_positives) > 0
        else 0.0
    )

    recall = (
        true_positives / (true_positives + false_negatives)
        if (true_positives + false_negatives) > 0
        else 0.0
    )

    f1_score = (
        2 * precision * recall / (precision + recall)
        if (precision + recall) > 0
        else 0.0
    )

    ocr_success_rate = (
        ocr_success / ocr_attempts
        if ocr_attempts > 0
        else 0.0
    )

    # ==================================================
    # 9. RUN ULTRALYTICS mAP VALIDATION
    # ==================================================

    map50 = None
    map50_95 = None

    if RUN_MAP_VALIDATION:

        print("\nRunning Ultralytics mAP validation...")

        val_metrics = model.val(
            data=str(DATA_YAML),
            split="val",
            imgsz=IMAGE_SIZE,
            batch=BATCH_SIZE,
            device="cpu",
            workers=0,
            plots=True,
            project=str(REPORT_DIR),
            name="yolo_validation",
            exist_ok=True,
            verbose=False
        )

        map50 = float(val_metrics.box.map50)
        map50_95 = float(val_metrics.box.map)

    # ==================================================
    # 10. SAVE PREDICTION CSV
    # ==================================================

    prediction_fields = [
        "image",
        "actual_bbox",
        "predicted_bbox",
        "yolo_confidence",
        "predicted_plate",
        "ocr_confidence",
        "iou",
        "detection_status",
        "ocr_status"
    ]

    with open(
        PREDICTION_CSV,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=prediction_fields
        )

        writer.writeheader()
        writer.writerows(all_rows)

    # ==================================================
    # 11. SAVE FINAL METRICS CSV
    # ==================================================

    metrics = [

        ["Metric", "Value"],

        ["Total images", len(image_files)],

        ["Ground-truth plates", total_gt],

        ["Predicted plates", total_predictions],

        ["True positives", true_positives],

        ["False positives", false_positives],

        ["False negatives", false_negatives],

        ["Precision", f"{precision * 100:.2f}%"],

        ["Recall", f"{recall * 100:.2f}%"],

        ["F1-score", f"{f1_score * 100:.2f}%"],

        [
            "mAP@50",
            f"{map50 * 100:.2f}%" if map50 is not None else "Not calculated"
        ],

        [
            "mAP@50-95",
            f"{map50_95 * 100:.2f}%" if map50_95 is not None else "Not calculated"
        ],

        ["OCR attempts", ocr_attempts],

        ["OCR successful", ocr_success],

        ["OCR failed", ocr_attempts - ocr_success],

        [
            "OCR success rate",
            f"{ocr_success_rate * 100:.2f}%"
        ]

    ]

    with open(
        METRICS_CSV,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)
        writer.writerows(metrics)

    # ==================================================
    # 12. PRINT FINAL REPORT
    # ==================================================

    print("\n======================================")
    print("SMARTGATE BATCH EVALUATION REPORT")
    print("======================================")

    print("Images:", len(image_files))
    print("Ground-truth plates:", total_gt)
    print("Predicted plates:", total_predictions)

    print("True positives:", true_positives)
    print("False positives:", false_positives)
    print("False negatives:", false_negatives)

    print(f"\nPrecision: {precision * 100:.2f}%")
    print(f"Recall:    {recall * 100:.2f}%")
    print(f"F1-score:  {f1_score * 100:.2f}%")

    if map50 is not None:
        print(f"mAP@50:    {map50 * 100:.2f}%")
        print(f"mAP@50-95: {map50_95 * 100:.2f}%")

    print("\nOCR attempts:", ocr_attempts)
    print("OCR successful:", ocr_success)
    print("OCR failed:", ocr_attempts - ocr_success)

    print(
        f"OCR success rate: {ocr_success_rate * 100:.2f}%"
    )

    print("\nPrediction CSV:", PREDICTION_CSV)
    print("Metrics CSV:", METRICS_CSV)
    print("Plate crops:", CROP_DIR)

    print("\nBATCH EVALUATION COMPLETED")


# ==================================================
# 13. EXECUTION
# ==================================================

if __name__ == "__main__":

    try:
        run_batch_evaluation()

    except Exception as error:

        print("\nBATCH EVALUATION ERROR:", error)
        raise
