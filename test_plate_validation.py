
import pytest

from src.vision.plate_validation import (
    normalize_plate,
    validate_plate,
    classify_plate,
    should_review_plate
)


# 1. Test valid registration numbers
@pytest.mark.parametrize("plate", [
    "TN01AB1234",
    "KA03MN5678",
    "MH12DE1433",
    "DL05CA1234",
    "INDTN01AB1234",
    "22BH1234AB"
])
def test_valid_registration_numbers(plate):
    assert validate_plate(plate) is True


# 2. Test invalid registration numbers
@pytest.mark.parametrize("plate", [
    "TN01A81234",
    "XX99AB1234",
    "TNAB1234",
    "123456",
    "INVALID",
    "TN01AB12345"
])
def test_invalid_registration_numbers(plate):
    assert validate_plate(plate) is False


# 3. Test empty OCR results
@pytest.mark.parametrize("plate", ["", None, "   "])
def test_empty_ocr_results(plate):
    result = classify_plate(plate)

    assert result["valid"] is False
    assert result["type"] == "Unknown"
    assert result["message"] == "No registration text detected"


# 4. Test text normalization
@pytest.mark.parametrize("raw, expected", [
    ("tn 01 ab 1234", "TN01AB1234"),
    ("TN-01-AB-1234", "TN01AB1234"),
    ("ind tn 01 ab 1234", "INDTN01AB1234"),
    ("22 bh 1234 ab", "22BH1234AB")
])
def test_text_normalization(raw, expected):
    assert normalize_plate(raw) == expected


# 5. Test confidence-based manual review
def test_low_confidence_requires_review():
    assert should_review_plate(0.45, True) is True


def test_high_confidence_does_not_require_review():
    assert should_review_plate(0.95, True) is False


def test_invalid_plate_requires_review():
    assert should_review_plate(0.95, False) is True


def test_boundary_confidence_requires_review():
    assert should_review_plate(0.80, True) is True
