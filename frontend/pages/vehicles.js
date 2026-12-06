
const API_URL = "http://127.0.0.1:8000";

const form = document.getElementById("vehicleForm");

const registrationInput = document.getElementById(
    "registrationNumber"
);

const vehicleTypeInput = document.getElementById("vehicleType");

const ownerNameInput = document.getElementById("ownerName");

const validationMessage = document.getElementById(
    "validationMessage"
);

const resultMessage = document.getElementById("resultMessage");

const submitButton = document.getElementById("submitButton");


// ==========================================
// 1. INDIAN NUMBER PLATE REGEX
// ==========================================

// Standard Indian registration:
// TN01AB1234
// KA03MN5678
// MH12DE1433
//
// Bharat Series:
// 22BH1234AB

const standardPlateRegex =
    /^[A-Z]{2}[0-9]{2}[A-Z]{1,2}[0-9]{1,4}$/;

const bharatPlateRegex =
    /^[0-9]{2}BH[0-9]{4}[A-HJ-NP-Z]{1,2}$/;


// ==========================================
// 2. VALIDATION FUNCTION
// ==========================================

function validateNumberPlate(number) {

    const plate = number
        .replace(/\s+/g, "")
        .toUpperCase();

    if (plate.length === 0) {
        return {
            valid: false,
            message: "Please enter a registration number."
        };
    }

    if (standardPlateRegex.test(plate)) {
        return {
            valid: true,
            message: "Valid Indian vehicle registration format."
        };
    }

    if (bharatPlateRegex.test(plate)) {
        return {
            valid: true,
            message: "Valid Bharat Series registration format."
        };
    }

    return {
        valid: false,
        message:
            "Invalid format. Examples: TN01AB1234 or 22BH1234AB."
    };
}


// ==========================================
// 3. LIVE VALIDATION
// ==========================================

registrationInput.addEventListener("input", function () {

    // Automatically convert input to uppercase.
    const cleaned = this.value
        .replace(/\s+/g, "")
        .toUpperCase();

    this.value = cleaned;

    const result = validateNumberPlate(cleaned);

    if (result.valid) {

        registrationInput.classList.remove("invalid");
        registrationInput.classList.add("valid");

        validationMessage.textContent = "✓ " + result.message;
        validationMessage.className = "message success";

        submitButton.disabled = false;

    } else {

        registrationInput.classList.remove("valid");
        registrationInput.classList.add("invalid");

        validationMessage.textContent = "✗ " + result.message;
        validationMessage.className = "message error";

        submitButton.disabled = true;
    }

});


// ==========================================
// 4. FORM SUBMISSION
// ==========================================

form.addEventListener("submit", async function (event) {

    event.preventDefault();

    const registrationNumber = registrationInput.value.trim();

    const validation = validateNumberPlate(registrationNumber);

    if (!validation.valid) {
        resultMessage.textContent = validation.message;
        resultMessage.className = "error";
        return;
    }

    if (!vehicleTypeInput.value) {
        resultMessage.textContent = "Please select a vehicle type.";
        resultMessage.className = "error";
        return;
    }

    const payload = {
        registration_number: registrationNumber,
        vehicle_type: vehicleTypeInput.value,
        owner_name: ownerNameInput.value.trim()
    };

    submitButton.disabled = true;
    submitButton.textContent = "Registering...";
    resultMessage.textContent = "";

    try {

        const response = await fetch(`${API_URL}/vehicles/`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (!response.ok) {
            const detail = data.detail || "Registration failed.";

            throw new Error(
                typeof detail === "string"
                    ? detail
                    : JSON.stringify(detail)
            );
        }

        const vehicle = data.vehicle || data;

        resultMessage.textContent =
            `✓ Vehicle ${vehicle.registration_number || registrationNumber} registered successfully!`;

        resultMessage.className = "success";

        form.reset();

        registrationInput.classList.remove("valid", "invalid");

        validationMessage.textContent =
            "Enter your vehicle registration number.";

        validationMessage.className = "message";

    } catch (error) {

        resultMessage.textContent = error.message.includes("Failed to fetch")
            ? "Cannot connect to SmartGate API. Check that FastAPI is running."
            : error.message;

        resultMessage.className = "error";

    } finally {

        submitButton.textContent = "Register Vehicle";

        submitButton.disabled =
            !validateNumberPlate(registrationInput.value).valid
            || !vehicleTypeInput.value;
    }

});

// ==========================================
// 5. VEHICLE TYPE VALIDATION
// ==========================================

vehicleTypeInput.addEventListener("change", function () {

    const plateValid =
        validateNumberPlate(registrationInput.value).valid;

    submitButton.disabled =
        !plateValid || !this.value;

});
