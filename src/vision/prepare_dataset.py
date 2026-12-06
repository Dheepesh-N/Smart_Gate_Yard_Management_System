
import os
import random
import shutil
from pathlib import Path

# SmartGate project directory
BASE_DIR = Path(__file__).resolve().parents[2]

DATASET_DIR = BASE_DIR / "data" / "license_plate_dataset"

RAW_IMAGE_DIR = DATASET_DIR / "raw" / "images"
RAW_LABEL_DIR = DATASET_DIR / "raw" / "labels"

TRAIN_IMAGE_DIR = DATASET_DIR / "images" / "train"
VAL_IMAGE_DIR = DATASET_DIR / "images" / "val"

TRAIN_LABEL_DIR = DATASET_DIR / "labels" / "train"
VAL_LABEL_DIR = DATASET_DIR / "labels" / "val"

# Supported image formats
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp"}

# Reproducible split
random.seed(42)

# Create output directories
for folder in [
    TRAIN_IMAGE_DIR,
    VAL_IMAGE_DIR,
    TRAIN_LABEL_DIR,
    VAL_LABEL_DIR
]:
    folder.mkdir(parents=True, exist_ok=True)

# Find all images
images = [
    file for file in RAW_IMAGE_DIR.iterdir()
    if file.is_file() and file.suffix.lower() in IMAGE_EXTENSIONS
]

valid_pairs = []
missing_labels = []
invalid_labels = []

# Verify image and annotation pairs
for image_path in images:

    label_path = RAW_LABEL_DIR / (image_path.stem + ".txt")

    if not label_path.exists():
        missing_labels.append(image_path.name)
        continue

    try:
        with open(label_path, "r") as file:
            lines = file.readlines()

        valid = True

        for line in lines:
            values = line.strip().split()

            if len(values) != 5:
                valid = False
                break

            class_id, *coordinates = values

            class_id = int(class_id)
            coordinates = [float(value) for value in coordinates]

            if class_id != 0:
                valid = False
                break

            if not all(0 <= value <= 1 for value in coordinates):
                valid = False
                break

            _, _, box_width, box_height = coordinates

            if box_width <= 0 or box_height <= 0:
                valid = False
                break

        if valid:
            valid_pairs.append((image_path, label_path))
        else:
            invalid_labels.append(image_path.name)

    except (ValueError, OSError):
        invalid_labels.append(image_path.name)

# Stop if dataset has problems
print("Total images:", len(images))
print("Valid image-label pairs:", len(valid_pairs))
print("Missing labels:", len(missing_labels))
print("Invalid labels:", len(invalid_labels))

if not valid_pairs:
    raise ValueError("No valid image-label pairs found!")

# Shuffle and split
random.shuffle(valid_pairs)

split_index = int(len(valid_pairs) * 0.8)

train_data = valid_pairs[:split_index]
val_data = valid_pairs[split_index:]

# Copy training files
for image_path, label_path in train_data:
    shutil.copy2(image_path, TRAIN_IMAGE_DIR / image_path.name)
    shutil.copy2(label_path, TRAIN_LABEL_DIR / label_path.name)

# Copy validation files
for image_path, label_path in val_data:
    shutil.copy2(image_path, VAL_IMAGE_DIR / image_path.name)
    shutil.copy2(label_path, VAL_LABEL_DIR / label_path.name)

print("\nDataset preparation completed!")
print("Training images:", len(train_data))
print("Validation images:", len(val_data))
print("Dataset location:", DATASET_DIR)
