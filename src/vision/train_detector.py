
import os
import shutil
from pathlib import Path
from ultralytics import YOLO

# SmartGate project root
BASE_DIR = Path(__file__).resolve().parents[2]

DATASET_PATH = BASE_DIR / "data" / "license_plate.yaml"
MODEL_DIR = BASE_DIR / "models"
RUNS_DIR = BASE_DIR / "runs"

MODEL_DIR.mkdir(exist_ok=True)

# Load pretrained YOLO11 nano model
model = YOLO("yolo11n.pt")

# Train the license plate detector
model.train(
    data=str(DATASET_PATH),
    epochs=30,
    imgsz=416,
    batch=2,
    device="cpu",
    workers=0,
    project=str(RUNS_DIR),
    name="smartgate_plate",
    exist_ok=True
)

# Find the best trained weights
best_model = (
    RUNS_DIR /
    "smartgate_plate" /
    "weights" /
    "best.pt"
)

# Copy model into SmartGate/models
if best_model.exists():

    destination = MODEL_DIR / "license_plate.pt"

    shutil.copy2(best_model, destination)

    print("\nTraining completed successfully!")
    print("Model saved at:", destination)

else:
    print("Error: Trained model not found!")
