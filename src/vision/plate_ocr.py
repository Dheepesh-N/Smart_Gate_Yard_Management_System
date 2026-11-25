
import re
from paddleocr import PaddleOCR

ocr = PaddleOCR(
    use_doc_orientation_classify=False,
    use_doc_unwarping=False,
    use_textline_orientation=False,
    engine="paddle"
)

def read_plate(image_path):

    results = ocr.predict(image_path)

    for result in results:

        data = result.json["res"]

        texts = data.get("rec_texts", [])
        scores = data.get("rec_scores", [])

        valid_texts = []
        valid_scores = []

        for text, score in zip(texts, scores):

            text = text.upper()

            # Remove spaces and special characters
            text = re.sub(r"[^A-Z0-9]", "", text)

            # Remove IND marking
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
