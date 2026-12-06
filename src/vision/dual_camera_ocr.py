
import cv2
import time
import threading
import queue

from pathlib import Path

# Existing SmartGate modules
from plate_detector import detect_plate_from_frame
from image_processor import preprocess_plate
from plate_ocr import read_plate

from plate_validation import (
    normalize_plate,
    validate_plate,
    should_review_plate
)


# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / "live_ocr"


# ==================================================
# 2. ANDROID CAMERA URLS
# ==================================================

CAMERAS = {
    "ENTRY": "https://10.89.188.28:8080/video",

    # Replace with your second phone's actual IP
    "EXIT": "https://10.89.188.101:8080/video"
}


# ==================================================
# 3. PERFORMANCE SETTINGS
# A single OCR worker can be slow on CPU. Each camera is allowed only
# one outstanding OCR job (queued or currently processing), preventing
# repeated stale crops from accumulating.
# ==================================================

DISPLAY_WIDTH = 640
DISPLAY_HEIGHT = 360

# YOLO interval for each camera
YOLO_INTERVAL = 0.7

# Minimum YOLO confidence before requesting OCR
YOLO_CONFIDENCE_THRESHOLD = 0.70

# Minimum time between OCR requests per camera
OCR_COOLDOWN = 5

# PaddleOCR confidence threshold
OCR_CONFIDENCE_THRESHOLD = 0.80

# Maximum pending OCR jobs
OCR_QUEUE_SIZE = 1

RECONNECT_DELAY = 3


# ==================================================
# 4. SHARED DATA
# ==================================================

stop_event = threading.Event()

data_lock = threading.Lock()

ocr_queue = queue.Queue(maxsize=OCR_QUEUE_SIZE)

camera_data = {}

camera_locks = {}

last_ocr_submit = {}
ocr_busy = {}


for name in CAMERAS:

    camera_data[name] = {
        "connected": False,
        "frame": None,
        "status": "Connecting...",
        "bbox": None,
        "yolo_confidence": 0.0,
        "detections": 0,
        "ocr_result": "Waiting for plate...",
        "ocr_status": "Not processed",
        "ocr_captured_at": "--"
    }

    camera_locks[name] = threading.Lock()

    last_ocr_submit[name] = 0
    ocr_busy[name] = False


# ==================================================
# 5. CAMERA CAPTURE THREAD
# ==================================================

def camera_worker(camera_name, camera_url):

    while not stop_event.is_set():

        print(f"[{camera_name}] Connecting...")

        cap = cv2.VideoCapture(camera_url)

        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

        if not cap.isOpened():

            print(f"[{camera_name}] Connection failed.")

            cap.release()

            with camera_locks[camera_name]:

                camera_data[camera_name]["connected"] = False
                camera_data[camera_name]["status"] = "Connection failed"

            time.sleep(RECONNECT_DELAY)

            continue

        print(f"[{camera_name}] Connected successfully!")

        with camera_locks[camera_name]:

            camera_data[camera_name]["connected"] = True
            camera_data[camera_name]["status"] = "Searching for plate..."

        while not stop_event.is_set():

            success, frame = cap.read()

            if not success:

                print(f"[{camera_name}] Stream interrupted.")

                break

            frame = cv2.resize(
                frame,
                (DISPLAY_WIDTH, DISPLAY_HEIGHT),
                interpolation=cv2.INTER_AREA
            )

            with camera_locks[camera_name]:

                camera_data[camera_name]["frame"] = frame

        cap.release()

        with camera_locks[camera_name]:

            camera_data[camera_name]["connected"] = False
            camera_data[camera_name]["status"] = "Reconnecting..."
            camera_data[camera_name]["frame"] = None
            camera_data[camera_name]["bbox"] = None

        if not stop_event.is_set():

            time.sleep(RECONNECT_DELAY)

    print(f"[{camera_name}] Camera stopped.")


# ==================================================
# 6. OCR WORKER
# Runs PaddleOCR in the background
# ==================================================

def ocr_worker():

    print("[OCR] Background worker started.")

    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    while not stop_event.is_set() or not ocr_queue.empty():

        try:

            job = ocr_queue.get(timeout=0.2)

        except queue.Empty:

            continue

        camera_name = job["camera"]
        crop = job["crop"]
        yolo_confidence = job["yolo_confidence"]
        captured_at = job["captured_at"]
        ocr_start = time.perf_counter()

        try:

            print(f"\n[{camera_name}] Starting OCR...")

            # One reusable pair of files per camera.
            # The single OCR worker processes jobs sequentially.
            crop_path = PROCESSED_DIR / f"{camera_name.lower()}_crop.png"

            enhanced_path = (
                PROCESSED_DIR / f"{camera_name.lower()}_enhanced.png"
            )

            # --------------------------------------
            # SAVE DETECTED PLATE CROP
            # --------------------------------------

            saved = cv2.imwrite(
                str(crop_path),
                crop
            )

            if not saved:

                raise RuntimeError("Could not save plate crop")

            # --------------------------------------
            # IMAGE PREPROCESSING
            # --------------------------------------

            preprocess_plate(
                str(crop_path),
                str(enhanced_path)
            )

            # --------------------------------------
            # PADDLE OCR
            # --------------------------------------

            ocr_result = read_plate(str(enhanced_path)) or {}

            raw_plate = ocr_result.get("plate_number", "")

            ocr_confidence = float(
                ocr_result.get("confidence", 0.0) or 0.0
            )

            # --------------------------------------
            # NORMALIZATION
            # --------------------------------------

            plate_number = normalize_plate(raw_plate)

            # --------------------------------------
            # VALIDATION
            # --------------------------------------

            is_valid = validate_plate(plate_number)

            needs_review = should_review_plate(
                confidence=ocr_confidence,
                is_valid=is_valid,
                threshold=OCR_CONFIDENCE_THRESHOLD
            )

            if not plate_number:

                status = "No Plate Text Detected"

            elif needs_review:

                status = "Needs Verification"

            else:

                status = "Accepted"

            # --------------------------------------
            # DISPLAY RESULT IN TERMINAL
            # --------------------------------------

            print("\n========== SMARTGATE LIVE OCR ==========")

            print("Camera          :", camera_name)
            print("Captured at     :", time.strftime("%H:%M:%S", time.localtime(captured_at)))

            print("YOLO Confidence :", round(yolo_confidence, 3))

            print("Plate Number    :", plate_number or "Not detected")

            print("OCR Confidence  :", ocr_confidence)

            print("Valid           :", is_valid)

            print("Status          :", status)

            print("========================================\n")

            # --------------------------------------
            # UPDATE CAMERA DISPLAY
            # --------------------------------------

            with camera_locks[camera_name]:

                camera_data[camera_name]["ocr_result"] = (
                    plate_number or "Not detected"
                )

                camera_data[camera_name]["ocr_status"] = status
                camera_data[camera_name]["ocr_captured_at"] = time.strftime(
                    "%H:%M:%S", time.localtime(captured_at)
                )

        except Exception as error:

            print(f"[{camera_name}] OCR error: {error}")

            with camera_locks[camera_name]:

                camera_data[camera_name]["ocr_result"] = "OCR Error"

                camera_data[camera_name]["ocr_status"] = (
                    "Needs Verification"
                )

        finally:

            with camera_locks[camera_name]:
                ocr_busy[camera_name] = False

            ocr_queue.task_done()

    print("[OCR] Background worker stopped.")


# ==================================================
# 7. MAIN APPLICATION
# ==================================================

def main():

    print("\n======================================")
    print(" SMARTGATE DUAL CAMERA + OCR SYSTEM")
    print("======================================")

    print("Loading YOLO and PaddleOCR...")

    # ----------------------------------------------
    # START CAMERA THREADS
    # ----------------------------------------------

    camera_threads = []

    for camera_name, camera_url in CAMERAS.items():

        thread = threading.Thread(
            target=camera_worker,
            args=(camera_name, camera_url),
            daemon=True
        )

        thread.start()

        camera_threads.append(thread)

    # ----------------------------------------------
    # START SINGLE OCR THREAD
    # ----------------------------------------------

    ocr_thread = threading.Thread(
        target=ocr_worker,
        daemon=True
    )

    ocr_thread.start()

    print("\nBoth camera connections started.")

    print("Press Q to stop.\n")

    last_yolo_time = {
        name: 0
        for name in CAMERAS
    }

    # ----------------------------------------------
    # MAIN VIDEO LOOP
    # ----------------------------------------------

    try:

        while not stop_event.is_set():

            current_time = time.time()

            for camera_name in CAMERAS:

                with camera_locks[camera_name]:

                    data = camera_data[camera_name]

                    connected = data["connected"]

                    frame = (
                        data["frame"].copy()
                        if data["frame"] is not None
                        else None
                    )

                if not connected or frame is None:

                    continue

                # ==================================
                # YOLO DETECTION
                # ==================================

                if (
                    current_time - last_yolo_time[camera_name]
                    >= YOLO_INTERVAL
                ):

                    last_yolo_time[camera_name] = current_time

                    try:

                        result = detect_plate_from_frame(frame)

                        if result["detected"]:

                            confidence = result["confidence"]

                            bbox = result["bbox"]

                            with camera_locks[camera_name]:

                                camera_data[camera_name]["status"] = (
                                    "PLATE DETECTED"
                                )

                                camera_data[camera_name]["bbox"] = bbox

                                camera_data[camera_name]["yolo_confidence"] = (
                                    confidence
                                )

                                camera_data[camera_name]["detections"] += 1

                            # ==================================
                            # OCR TRIGGER
                            # ==================================

                            if (
                                confidence >= YOLO_CONFIDENCE_THRESHOLD
                                and not ocr_busy[camera_name]
                                and current_time - last_ocr_submit[camera_name]
                                >= OCR_COOLDOWN
                            ):

                                job = {
                                    "camera": camera_name,
                                    "crop": result["crop"].copy(),
                                    "yolo_confidence": confidence,
                                    "captured_at": current_time
                                }

                                try:

                                    # Mark busy before enqueueing so the worker
                                    # cannot finish before this flag is set.
                                    ocr_busy[camera_name] = True
                                    ocr_queue.put_nowait(job)

                                    last_ocr_submit[camera_name] = (
                                        current_time
                                    )

                                    print(
                                        f"[{camera_name}] "
                                        "Plate sent for OCR."
                                    )

                                    with camera_locks[camera_name]:

                                        camera_data[camera_name][
                                            "ocr_status"
                                        ] = "OCR processing..."

                                except queue.Full:

                                    ocr_busy[camera_name] = False

                                    print(
                                        f"[{camera_name}] "
                                        "OCR queue full. Skipping this detection."
                                    )

                        else:

                            with camera_locks[camera_name]:

                                camera_data[camera_name]["status"] = (
                                    "Searching for plate..."
                                )

                                camera_data[camera_name]["bbox"] = None

                    except Exception as error:

                        print(
                            f"[{camera_name}] YOLO error:",
                            error
                        )

                # ==================================
                # GET DISPLAY INFORMATION
                # ==================================

                with camera_locks[camera_name]:

                    data = camera_data[camera_name]

                    bbox = data["bbox"]

                    confidence = data["yolo_confidence"]

                    status = data["status"]

                    ocr_result = data["ocr_result"]

                    ocr_status = data["ocr_status"]
                    ocr_captured_at = data["ocr_captured_at"]

                    detection_count = data["detections"]

                # ==================================
                # DRAW YOLO BOUNDING BOX
                # ==================================

                if bbox is not None:

                    x1, y1, x2, y2 = bbox

                    cv2.rectangle(
                        frame,
                        (x1, y1),
                        (x2, y2),
                        (0, 255, 0),
                        2
                    )

                    cv2.putText(
                        frame,
                        f"YOLO: {confidence:.2f}",
                        (x1, max(25, y1 - 10)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0, 255, 0),
                        2
                    )

                # ==================================
                # CAMERA TITLE
                # ==================================

                cv2.putText(
                    frame,
                    f"SMARTGATE - {camera_name}",
                    (15, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65,
                    (255, 255, 255),
                    2
                )

                # ==================================
                # DETECTION STATUS
                # ==================================

                cv2.putText(
                    frame,
                    status,
                    (15, 65),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0) if bbox is not None else (0, 255, 255),
                    2
                )

                # ==================================
                # OCR RESULT
                # ==================================

                cv2.putText(
                    frame,
                    f"LAST OCR: {ocr_result[:22]}",
                    (15, 100),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (255, 255, 255),
                    2
                )

                cv2.putText(
                    frame,
                    f"OCR at {ocr_captured_at} | {ocr_status}",
                    (15, 130),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 255, 255),
                    2
                )

                cv2.putText(
                    frame,
                    f"Detections: {detection_count}",
                    (15, 160),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (255, 255, 255),
                    2
                )

                # ==================================
                # SHOW CAMERA
                # ==================================

                cv2.imshow(
                    f"SmartGate - {camera_name} Camera",
                    frame
                )

            # --------------------------------------
            # STOP APPLICATION
            # --------------------------------------

            if cv2.waitKey(1) & 0xFF == ord("q"):

                stop_event.set()

                break

            time.sleep(0.005)

    except KeyboardInterrupt:

        print("\nStopping SmartGate...")

        stop_event.set()

    finally:

        stop_event.set()

        for thread in camera_threads:

            thread.join(timeout=4)

        ocr_thread.join(timeout=10)

        cv2.destroyAllWindows()

        print("\n======================================")
        print(" SMARTGATE DUAL CAMERA OCR STOPPED")
        print("======================================")


# ==================================================
# 8. START PROGRAM
# ==================================================

if __name__ == "__main__":

    main()
