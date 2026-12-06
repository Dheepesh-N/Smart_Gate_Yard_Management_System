
import re
import time
from paddleocr import PaddleOCR

print("Initializing PaddleOCR...")
init_start = time.perf_counter()

ocr = PaddleOCR(
    use_doc_orientation_classify=False,
    use_doc_unwarping=False,
    use_textline_orientation=False,
    engine="paddle"
)

init_time = time.perf_counter() - init_start
print(f"PaddleOCR initialization: {init_time:.2f} seconds")


def read_plate(image_path):

    ocr_start = time.perf_counter()

    results = ocr.predict(image_path)

    ocr_time = time.perf_counter() - ocr_start
    print(f"PaddleOCR prediction: {ocr_time:.2f} seconds")

    for result in results:

        data = result.json["res"]

        texts = data.get("rec_texts", [])
        scores = data.get("rec_scores", [])

        valid_texts = []
        valid_scores = []

        for text, score in zip(texts, scores):

            text = text.upper()
            text = re.sub(r"[^A-Z0-9]", "", text)
            text = text.replace("IND", "")

            if text:
                valid_texts.append(text)
                valid_scores.append(float(score))

        plate_text = "".join(valid_texts)

        confidence = (
            sum(valid_scores) / len(valid_scores)
            if valid_scores else 0
        )

        return {
            "plate_number": plate_text,
            "confidence": round(confidence, 3)
        }

    return {
        "plate_number": "",
        "confidence": 0.0
    }
