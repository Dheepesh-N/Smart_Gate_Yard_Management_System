
import cv2
import os


def preprocess_plate(image_path, output_path):

    # Read cropped plate
    img = cv2.imread(image_path)

    if img is None:
        raise ValueError("Cropped image not found")

    # Resize image
    img = cv2.resize(
        img,
        None,
        fx=3,
        fy=3,
        interpolation=cv2.INTER_CUBIC
    )

    # Convert to grayscale
    gray = cv2.cvtColor(
        img,
        cv2.COLOR_BGR2GRAY
    )

    # Remove noise
    filtered = cv2.bilateralFilter(
        gray, 9, 75, 75
    )

    # Improve contrast
    clahe = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8)
    )

    enhanced = clahe.apply(filtered)

    # Create output directory
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # Save enhanced image
    cv2.imwrite(output_path, enhanced)

    return output_path


if __name__ == "__main__":

    result = preprocess_plate(
        "data/processed/cropped_plate.png",
        "data/processed/enhanced_plate.png"
    )

    print("Enhanced plate saved:", result)
