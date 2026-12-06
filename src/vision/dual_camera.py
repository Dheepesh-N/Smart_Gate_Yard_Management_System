
import cv2
import time
import threading

from plate_detector import detect_plate_from_frame


# ==================================================
# 1. CAMERA CONFIGURATION
# ==================================================

CAMERAS = {
    "ENTRY": "https://10.89.188.28:8080/video",

    # Replace this with your second phone's actual IP
    "EXIT": "https://10.89.188.101:8080/video"
}


# ==================================================
# 2. PERFORMANCE SETTINGS
# ==================================================

DISPLAY_WIDTH = 640
DISPLAY_HEIGHT = 360

# YOLO interval for EACH camera
YOLO_INTERVAL = 0.7

# Retry camera connection after failure
RECONNECT_DELAY = 3


# ==================================================
# 3. SHARED CAMERA DATA
# ==================================================

camera_data = {}

camera_locks = {}

stop_event = threading.Event()


for name in CAMERAS:

    camera_data[name] = {
        "connected": False,
        "frame": None,
        "status": "Connecting...",
        "bbox": None,
        "confidence": 0.0,
        "detections": 0
    }

    camera_locks[name] = threading.Lock()


# ==================================================
# 4. CAMERA CAPTURE THREAD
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

            # Store the latest frame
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

    print(f"[{camera_name}] Camera worker stopped.")


# ==================================================
# 5. MAIN PROGRAM
# ==================================================

def main():

    print("\n======================================")
    print(" SMARTGATE DUAL CAMERA YOLO SYSTEM")
    print("======================================")

    print("Loading shared YOLO detector...")

    # Start both camera capture threads
    threads = []

    for camera_name, camera_url in CAMERAS.items():

        thread = threading.Thread(
            target=camera_worker,
            args=(camera_name, camera_url),
            daemon=True
        )

        thread.start()

        threads.append(thread)

    print("\nCamera connections started.")
    print("Press Q to stop.\n")

    last_yolo_time = {
        name: 0
        for name in CAMERAS
    }

    last_detection_time = time.time()

    try:

        while not stop_event.is_set():

            current_time = time.time()

            # --------------------------------------
            # PROCESS BOTH CAMERAS SEQUENTIALLY
            # --------------------------------------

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

                # ----------------------------------
                # RUN YOLO AT SELECTED INTERVAL
                # ----------------------------------

                if (
                    current_time - last_yolo_time[camera_name]
                    >= YOLO_INTERVAL
                ):

                    last_yolo_time[camera_name] = current_time

                    try:

                        result = detect_plate_from_frame(frame)

                        with camera_locks[camera_name]:

                            if result["detected"]:

                                camera_data[camera_name]["status"] = (
                                    "PLATE DETECTED"
                                )

                                camera_data[camera_name]["bbox"] = (
                                    result["bbox"]
                                )

                                camera_data[camera_name]["confidence"] = (
                                    result["confidence"]
                                )

                                camera_data[camera_name]["detections"] += 1

                                print(
                                    f"[{camera_name}] "
                                    f"Plate detected | "
                                    f"Confidence: "
                                    f"{result['confidence']:.3f}"
                                )

                            else:

                                camera_data[camera_name]["status"] = (
                                    "Searching for plate..."
                                )

                                camera_data[camera_name]["bbox"] = None

                                camera_data[camera_name]["confidence"] = 0.0

                    except Exception as error:

                        print(f"[{camera_name}] YOLO error: {error}")

                # ----------------------------------
                # GET LATEST DETECTION INFORMATION
                # ----------------------------------

                with camera_locks[camera_name]:

                    bbox = camera_data[camera_name]["bbox"]

                    confidence = camera_data[camera_name]["confidence"]

                    status = camera_data[camera_name]["status"]

                    count = camera_data[camera_name]["detections"]

                # ----------------------------------
                # DRAW BOUNDING BOX
                # ----------------------------------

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
                        f"PLATE {confidence:.2f}",
                        (x1, max(25, y1 - 10)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.65,
                        (0, 255, 0),
                        2
                    )

                # ----------------------------------
                # DISPLAY CAMERA STATUS
                # ----------------------------------

                cv2.putText(
                    frame,
                    f"SMARTGATE - {camera_name} CAMERA",
                    (15, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65,
                    (255, 255, 255),
                    2
                )

                cv2.putText(
                    frame,
                    status,
                    (15, 65),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0) if bbox is not None else (0, 255, 255),
                    2
                )

                cv2.putText(
                    frame,
                    f"Detection count: {count}",
                    (15, 95),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (255, 255, 255),
                    2
                )

                # ----------------------------------
                # SHOW CAMERA WINDOW
                # ----------------------------------

                cv2.imshow(
                    f"SmartGate - {camera_name} Camera",
                    frame
                )

            # --------------------------------------
            # EXIT
            # --------------------------------------

            if cv2.waitKey(1) & 0xFF == ord("q"):

                stop_event.set()
                break

            time.sleep(0.005)

    except KeyboardInterrupt:

        print("\nStopping cameras...")

        stop_event.set()

    finally:

        stop_event.set()

        for thread in threads:

            thread.join(timeout=4)

        cv2.destroyAllWindows()

        print("\n======================================")
        print("SMARTGATE DUAL CAMERA SESSION STOPPED")
        print("======================================")


# ==================================================
# 6. START APPLICATION
# ==================================================

if __name__ == "__main__":

    main()
