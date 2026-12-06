
const API_URL = "http://127.0.0.1:8000";

// HTML elements
const shipmentForm = document.getElementById("shipmentForm");
const shipmentNumber = document.getElementById("shipmentNumber");
const vehicleSelect = document.getElementById("vehicleId");
const cargoDescription = document.getElementById("cargoDescription");
const originInput = document.getElementById("origin");
const destinationInput = document.getElementById("destination");

const shipmentMessage = document.getElementById("shipmentMessage");
const operationMessage = document.getElementById("operationMessage");

const operationShipment = document.getElementById("operationShipment");
const loadingButton = document.getElementById("loadingButton");
const unloadingButton = document.getElementById("unloadingButton");

const shipmentTable = document.getElementById("shipmentTable");
const refreshButton = document.getElementById("refreshShipments");
const createButton = document.getElementById("createButton");

// Store API data
let vehicles = [];
let shipments = [];


// ==========================================
// COMMON API REQUEST
// ==========================================

async function apiRequest(endpoint, options = {}) {

    const headers = {
        ...options.headers
    };

    // Add Content-Type only when sending a request body
    if (options.body) {
        headers["Content-Type"] = "application/json";
    }

    const response = await fetch(`${API_URL}${endpoint}`, {
        ...options,
        headers: headers
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(
            data.detail || data.message || `Request failed (${response.status})`
        );
    }

    return data;
}

// ==========================================
// DISPLAY MESSAGE
// ==========================================

function showMessage(element, message, success = true) {

    element.textContent = message;
    element.style.color = success ? "green" : "red";
}


// ==========================================
// LOAD REGISTERED VEHICLES
// ==========================================

async function loadVehicles() {

    vehicleSelect.innerHTML = `
        <option value="">Loading vehicles...</option>
    `;

    try {

        const data = await apiRequest("/vehicles/");

        // Support array or wrapped API response
        vehicles = Array.isArray(data)
            ? data
            : data.vehicles || data.items || [];

        vehicleSelect.innerHTML = `
            <option value="">Select a vehicle</option>
        `;

        if (vehicles.length === 0) {

            vehicleSelect.innerHTML = `
                <option value="">No registered vehicles found</option>
            `;

            return;
        }

        vehicles.forEach(vehicle => {

            const option = document.createElement("option");

            option.value = vehicle.id;
            option.textContent = vehicle.registration_number;

            vehicleSelect.appendChild(option);
        });

    } catch (error) {

        vehicleSelect.innerHTML = `
            <option value="">Unable to load vehicles</option>
        `;

        console.error("Vehicle loading error:", error);
    }
}


// ==========================================
// REGISTER NEW SHIPMENT
// ==========================================

shipmentForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const referenceNumber = shipmentNumber.value.trim();
    const vehicleId = Number(vehicleSelect.value);
    const cargo = cargoDescription.value.trim();
    const origin = originInput.value.trim();
    const destination = destinationInput.value.trim();

    if (!vehicleId) {

        showMessage(
            shipmentMessage,
            "Please select a registered vehicle.",
            false
        );

        return;
    }

    if (!cargo) {

        showMessage(
            shipmentMessage,
            "Please enter the cargo description.",
            false
        );

        return;
    }

    const shipmentData = {
        reference_number: referenceNumber,
        vehicle_id: vehicleId,
        origin: origin,
        destination: destination
    };

    try {

        createButton.disabled = true;
        createButton.textContent = "Creating...";

        const data = await apiRequest("/shipments/", {
            method: "POST",
            body: JSON.stringify(shipmentData)
        });

        const createdShipment = data.shipment || data;

        showMessage(
            shipmentMessage,
            `Shipment ${createdShipment.reference_number || referenceNumber} registered successfully. Note: cargo description is not saved by the current backend.`
        );

        shipmentForm.reset();

        await loadShipments();

    } catch (error) {

        showMessage(
            shipmentMessage,
            error.message,
            false
        );

    } finally {

        createButton.disabled = false;
        createButton.textContent = "Create Shipment";
    }
});


// ==========================================
// LOAD ALL SHIPMENTS
// ==========================================

async function loadShipments() {

    const previousSelection = operationShipment.value;

    shipmentTable.innerHTML = `
        <tr>
            <td colspan="7">Loading shipment records...</td>
        </tr>
    `;

    try {

        const data = await apiRequest("/shipments/");

        shipments = Array.isArray(data)
            ? data
            : data.shipments || [];

        displayShipments();
        updateShipmentDropdown(previousSelection);

    } catch (error) {

        shipmentTable.innerHTML = `
            <tr>
                <td colspan="7">Unable to load shipment records.</td>
            </tr>
        `;

        console.error("Shipment loading error:", error);
    }
}


// ==========================================
// DISPLAY SHIPMENT TABLE
// ==========================================

function displayShipments() {

    shipmentTable.innerHTML = "";

    if (shipments.length === 0) {

        shipmentTable.innerHTML = `
            <tr>
                <td colspan="7">No shipments registered yet.</td>
            </tr>
        `;

        return;
    }

    shipments.forEach(shipment => {

        const vehicle = vehicles.find(
            item => item.id === shipment.vehicle_id
        );

        const row = document.createElement("tr");

        const values = [
            `${shipment.id} - ${shipment.reference_number}`,
            vehicle ? vehicle.registration_number : "Not assigned",
            "Not stored",
            shipment.origin || "-",
            shipment.destination || "-",
            shipment.loading_status || "Pending",
            shipment.unloading_status || "Pending"
        ];

        values.forEach(value => {

            const cell = document.createElement("td");
            cell.textContent = value;

            row.appendChild(cell);
        });

        shipmentTable.appendChild(row);
    });
}


// ==========================================
// UPDATE SHIPMENT DROPDOWN
// ==========================================

function updateShipmentDropdown(previousSelection = "") {

    operationShipment.innerHTML = `
        <option value="">Select a shipment</option>
    `;

    shipments.forEach(shipment => {

        const option = document.createElement("option");

        option.value = shipment.id;

        option.textContent =
            `${shipment.reference_number} (ID: ${shipment.id})`;

        operationShipment.appendChild(option);
    });

    if (
        shipments.some(
            shipment => String(shipment.id) === previousSelection
        )
    ) {
        operationShipment.value = previousSelection;
    }

    updateOperationButtons();
}


// ==========================================
// ENABLE / DISABLE OPERATION BUTTONS
// ==========================================

function updateOperationButtons() {

    const selected = operationShipment.value;

    loadingButton.disabled = !selected;
    unloadingButton.disabled = !selected;
}


// ==========================================
// MARK SHIPMENT AS LOADED
// ==========================================

loadingButton.addEventListener("click", async function () {

    const shipmentId = operationShipment.value;

    if (!shipmentId) return;

    try {

        loadingButton.disabled = true;
        loadingButton.textContent = "Updating...";

        await apiRequest(`/shipments/${shipmentId}/loading`, {
            method: "PATCH",
            body: JSON.stringify({
                status: "Completed"
            })
        });

        showMessage(
            operationMessage,
            "Shipment loading marked as completed."
        );

        await loadShipments();

    } catch (error) {

        showMessage(
            operationMessage,
            error.message,
            false
        );

    } finally {

        loadingButton.textContent = "Mark as Loaded";
        updateOperationButtons();
    }
});


// ==========================================
// MARK SHIPMENT AS UNLOADED
// ==========================================

unloadingButton.addEventListener("click", async function () {

    const shipmentId = operationShipment.value;

    if (!shipmentId) return;

    try {

        unloadingButton.disabled = true;
        unloadingButton.textContent = "Updating...";

        await apiRequest(`/shipments/${shipmentId}/unloading`, {
            method: "PATCH",
            body: JSON.stringify({
                status: "Completed"
            })
        });

        showMessage(
            operationMessage,
            "Shipment unloading marked as completed."
        );

        await loadShipments();

    } catch (error) {

        showMessage(
            operationMessage,
            error.message,
            false
        );

    } finally {

        unloadingButton.textContent = "Mark as Unloaded";
        updateOperationButtons();
    }
});


// ==========================================
// REFRESH SHIPMENTS
// ==========================================

refreshButton.addEventListener("click", async function () {

    await loadVehicles();
    await loadShipments();

    showMessage(
        operationMessage,
        "Shipment records refreshed."
    );
});


// ==========================================
// INITIALIZE PAGE
// ==========================================

operationShipment.addEventListener(
    "change",
    updateOperationButtons
);

async function initializeShipments() {

    await loadVehicles();
    await loadShipments();

    updateOperationButtons();
}

initializeShipments();
