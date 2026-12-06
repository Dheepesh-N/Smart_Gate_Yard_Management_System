
import cv2
from pathlib import Path

from plate_detector import detect_plate_from_frame


# --------------------------------------------------
# PATHS AND SETTINGS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

VIDEO_PATH = PROJECT_ROOT / "data" / "input" / "test_truck_video.mp4"

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

PROCESS_FPS = 3

# Keep the bounding box visible for 1.5 seconds
DISPLAY_HOLD_SECONDS = 1.5


# --------------------------------------------------
# OPEN VIDEO
# --------------------------------------------------

cap = cv2.VideoCapture(str(VIDEO_PATH))

if not cap.isOpened():
    raise RuntimeError(f"Cannot open video: {VIDEO_PATH}")

video_fps = cap.get(cv2.CAP_PROP_FPS)

if video_fps <= 0:
    video_fps = 25

frame_interval = max(1, round(video_fps / PROCESS_FPS))

hold_frames = int(video_fps * DISPLAY_HOLD_SECONDS)

frame_count = 0
detection_count = 0

last_bbox = None
last_confidence = 0
last_detection_frame = -hold_frames

print("--------------------------------")
print("SMARTGATE VIDEO PLATE DETECTION")
print("--------------------------------")
print("Video FPS:", video_fps)
print("YOLO processing FPS:", PROCESS_FPS)
print("Press Q to stop")
print("--------------------------------")


# --------------------------------------------------
# PROCESS VIDEO
# --------------------------------------------------

while True:

    success, frame = cap.read()

    if not success:
        break

    frame_count += 1

    # Run YOLO only on selected frames
    if frame_count % frame_interval == 0:

        detection = detect_plate_from_frame(frame)

        if detection["detected"]:

            detection_count += 1

            last_bbox = detection["bbox"]
            last_confidence = detection["confidence"]
            last_detection_frame = frame_count

            print(
                f"PLATE DETECTED! "
                f"Frame: {frame_count}, "
                f"Confidence: {last_confidence:.3f}"
            )

            # Save detected plate crop
            crop_path = OUTPUT_DIR / "video_detected_plate.png"

            cv2.imwrite(
                str(crop_path),
                detection["crop"]
            )

            print("Saved crop:", crop_path)

    # --------------------------------------------------
    # DRAW DETECTION BOX
    # --------------------------------------------------

    if (
        last_bbox is not None
        and frame_count - last_detection_frame <= hold_frames
    ):

        x1, y1, x2, y2 = last_bbox

        cv2.rectangle(
            frame,
            (x1, y1),
            (x2, y2),
            (0, 255, 0),
            3
        )

        label = f"PLATE DETECTED: {last_confidence:.2f}"

        cv2.putText(
            frame,
            label,
            (x1, max(30, y1 - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

    else:
        last_bbox = None

    # Display status
    cv2.putText(
        frame,
        f"Detections: {detection_count}",
        (20, 35),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 255),
        2
    )

    cv2.imshow(
        "SmartGate - Live Video Plate Detection",
        frame
    )

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break


# --------------------------------------------------
# CLEANUP
# --------------------------------------------------

cap.release()
cv2.destroyAllWindows()

print("--------------------------------")
print("VIDEO PROCESSING COMPLETED")
print("Total frames:", frame_count)
print("Frames with detections:", detection_count)
print("--------------------------------")

if detection_count > 0:
    print("Check data/processed/video_detected_plate.png")
else:
    print("No plates detected. Try a clearer video.")
