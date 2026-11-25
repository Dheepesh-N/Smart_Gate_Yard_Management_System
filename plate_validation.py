
import re


def normalize_plate(text):
    """
    Normalize OCR output by removing spaces and special characters.
    """
    if not text:
        return ""

    text = text.upper()
    text = re.sub(r"[^A-Z0-9]", "", text)

    return text


def validate_plate(plate):
    """
    Validate common Indian vehicle registration formats.
    """

    if not plate:
        return False

    plate = normalize_plate(plate)

    # Remove OCR prefix
    if plate.startswith("IND"):
        plate = plate[3:]

    # Valid Indian state/UT registration codes
    state_codes = {
        "AN", "AP", "AR", "AS", "BR", "CH", "CG",
        "DD", "DL", "GA", "GJ", "HR", "HP", "JK",
        "JH", "KA", "KL", "LA", "LD", "MH", "ML",
        "MN", "MP", "MZ", "NL", "OD", "PB", "PY",
        "RJ", "SK", "TN", "TR", "TS", "UK", "UP",
        "WB"
    }

    # Standard Indian registration
    standard_pattern = r"^([A-Z]{2})[0-9]{2}[A-Z]{1,3}[0-9]{4}$"

    # Bharat series registration
    bharat_pattern = r"^[0-9]{2}BH[0-9]{4}[A-Z]{1,2}$"

    match = re.fullmatch(standard_pattern, plate)

    if match:
        state_code = match.group(1)
        return state_code in state_codes

    return bool(re.fullmatch(bharat_pattern, plate))



def classify_plate(plate):
    """
    Classify OCR output as valid or unknown.
    """
    if not plate or not plate.strip():
        return {
            "valid": False,
            "type": "Unknown",
            "message": "No registration text detected"
        }

    normalized = normalize_plate(plate)
    is_valid = validate_plate(normalized)

    return {
        "valid": is_valid,
        "type": "Registration Number" if is_valid else "Unknown",
        "message": "Valid registration number" if is_valid
                   else "Invalid registration number"
    }


def should_review_plate(confidence, is_valid, threshold=0.80):
    """
    Check whether manual verification is required.
    """
    if not is_valid:
        return True

    return confidence <= threshold
