
import cv2
import time

CAMERA_URL = "http://10.89.188.101:8080/video"

# Target display frame rate
TARGET_FPS = 15

print("Connecting to SmartGate Entry Camera...")

cap = cv2.VideoCapture(CAMERA_URL)

# Reduce buffering where supported
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

if not cap.isOpened():
    print("Could not connect to camera")
    raise SystemExit(1)

print("Camera connected!")
print("Press Q to exit")

previous_time = time.time()
display_fps = 0

while True:

    success, frame = cap.read()

    if not success:
        print("Frame unavailable. Reconnecting may be needed.")
        break

    # Reduce resolution for smoother display
    frame = cv2.resize(
        frame,
        (640, 360),
        interpolation=cv2.INTER_AREA
    )

    current_time = time.time()
    elapsed = current_time - previous_time

    if elapsed > 0:
        display_fps = 1 / elapsed

    previous_time = current_time

    cv2.putText(
        frame,
        f"SmartGate Entry | FPS: {display_fps:.1f}",
        (15, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 0),
        2
    )

    cv2.imshow("SmartGate Live Entry Camera", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
