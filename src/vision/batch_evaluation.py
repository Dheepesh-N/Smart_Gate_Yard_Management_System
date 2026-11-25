import cv2
import csv
from pathlib import Path

# Project directories
BASE_DIR = Path(__file__).resolve().parents[2]

IMAGE_DIR = BASE_DIR / "data/evaluation/images"
LABEL_FILE = BASE_DIR / "data/evaluation/labels.csv"


def load_dataset():

    dataset = []

    with open(LABEL_FILE, "r") as file:

        reader = csv.DictReader(file)

        for row in reader:

            image_path = IMAGE_DIR / row["image"]

            image = cv2.imread(str(image_path))

            if image is None:
                print("Image not found:", image_path)
                continue

            dataset.append({
                "image": image,
                "image_name": row["image"],
                "plate_text": row["plate_text"],
                "bbox": (
                    int(row["x1"]),
                    int(row["y1"]),
                    int(row["x2"]),
                    int(row["y2"])
                )
            })

    return dataset


if __name__ == "__main__":

    data = load_dataset()

    print("Total images loaded:", len(data))

    for item in data:

        print("\nImage:", item["image_name"])
        print("Actual plate:", item["plate_text"])
        print("Ground truth box:", item["bbox"])
