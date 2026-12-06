
(() => {
    const API_URL = "http://127.0.0.1:8000";
    const VISION_ENDPOINT = `${API_URL}/vision/predict`;

    const visionForm = document.getElementById("visionForm");
    const truckImage = document.getElementById("truckImage");

    const detectButton = document.getElementById("detectButton");
    const resetButton = document.getElementById("resetVisionButton");

    const visionMessage = document.getElementById("visionMessage");

    const previewContainer = document.getElementById("previewContainer");
    const imagePreview = document.getElementById("imagePreview");

    const resultSection = document.getElementById("resultSection");

    const detectedNumber = document.getElementById("detectedNumber");
    const confidenceValue = document.getElementById("confidenceValue");
    const validationValue = document.getElementById("validationValue");
    const reviewValue = document.getElementById("reviewValue");
    const detectionStatus = document.getElementById("detectionStatus");
    const filenameValue = document.getElementById("filenameValue");
    const rawOcrValue = document.getElementById("rawOcrValue");

    const MAX_FILE_SIZE = 10 * 1024 * 1024;

    const ALLOWED_TYPES = [
        "image/jpeg",
        "image/png",
        "image/webp"
    ];

    let previewUrl = null;

    // Display messages.
    function showMessage(message, success = false) {
        visionMessage.textContent = message;
        visionMessage.style.color = success ? "green" : "red";
    }

    // Format confidence as percentage.
    function formatConfidence(confidence) {
        if (confidence === null || confidence === undefined) {
            return "Not available";
        }

        const value = Number(confidence);

        if (!Number.isFinite(value)) {
            return "Not available";
        }

        const percentage = value <= 1 ? value * 100 : value;

        return `${percentage.toFixed(2)}%`;
    }

    // Release the previous preview URL.
    function clearPreviewUrl() {
        if (previewUrl) {
            URL.revokeObjectURL(previewUrl);
            previewUrl = null;
        }
    }

    // Validate the selected image.
    function validateImage(file) {
        if (!file) {
            return "Please select a truck image.";
        }

        const extension = file.name.split(".").pop().toLowerCase();

        const allowedExtensions = ["jpg", "jpeg", "png", "webp"];

        if (
            !ALLOWED_TYPES.includes(file.type) &&
            !allowedExtensions.includes(extension)
        ) {
            return "Invalid image format. Upload JPG, JPEG, PNG or WEBP.";
        }

        if (file.size === 0) {
            return "The selected image is empty.";
        }

        if (file.size > MAX_FILE_SIZE) {
            return "Image size must not exceed 10 MB.";
        }

        return null;
    }

    // Show image preview when a file is selected.
    truckImage.addEventListener("change", () => {
        const file = truckImage.files[0];

        resultSection.hidden = true;
        showMessage("");

        clearPreviewUrl();

        if (!file) {
            previewContainer.hidden = true;
            return;
        }

        const error = validateImage(file);

        if (error) {
            showMessage(error);
            truckImage.value = "";
            previewContainer.hidden = true;
            return;
        }

        previewUrl = URL.createObjectURL(file);

        imagePreview.src = previewUrl;
        previewContainer.hidden = false;

        showMessage("Image selected successfully.", true);
    });

    // Display the API response.
    function displayResults(data) {
        detectedNumber.textContent =
            data.registration_number || "Number plate not detected";

        confidenceValue.textContent =
            formatConfidence(data.confidence);

        validationValue.textContent =
            data.is_valid === true
                ? "Valid"
                : data.is_valid === false
                    ? "Invalid"
                    : "Not available";

        reviewValue.textContent =
            data.review_required === true
                ? "Yes"
                : data.review_required === false
                    ? "No"
                    : "Not available";

        detectionStatus.textContent =
            data.status || "Not available";

        filenameValue.textContent =
            data.filename || "Not available";

        rawOcrValue.textContent =
            data.raw_ocr_text || "No OCR text extracted";

        resultSection.hidden = false;
    }

    // Upload image and request number plate detection.
    visionForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        const file = truckImage.files[0];

        const error = validateImage(file);

        if (error) {
            showMessage(error);
            return;
        }

        const formData = new FormData();

        // Backend expects the multipart field name "file".
        formData.append("file", file);

        detectButton.disabled = true;
        detectButton.textContent = "Detecting...";
        resultSection.hidden = true;

        showMessage(
            "Uploading image and detecting number plate. Please wait...",
            true
        );

        try {
            const response = await fetch(VISION_ENDPOINT, {
                method: "POST",
                body: formData
            });

            const data = await response.json().catch(() => ({}));

            if (!response.ok) {
                throw new Error(
                    data.detail || `Detection failed (${response.status})`
                );
            }

            displayResults(data);

            showMessage(
                "Number plate detection completed successfully.",
                true
            );

        } catch (error) {
            console.error("Vision API error:", error);

            showMessage(
                error.message ||
                "Unable to connect to SmartGate Vision API."
            );

        } finally {
            detectButton.disabled = false;
            detectButton.textContent = "Detect Number Plate";
        }
    });

    // Clear the form and results.
    resetButton.addEventListener("click", () => {
        visionForm.reset();

        clearPreviewUrl();

        imagePreview.removeAttribute("src");
        previewContainer.hidden = true;
        resultSection.hidden = true;

        showMessage("");
    });

})();
