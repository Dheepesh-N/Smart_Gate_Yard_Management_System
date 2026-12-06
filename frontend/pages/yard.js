
const API_URL = "http://127.0.0.1:8000";

// HTML elements
const slotForm = document.getElementById("slotForm");
const assignmentForm = document.getElementById("assignmentForm");

const slotNumberInput = document.getElementById("slotNumber");
const zoneInput = document.getElementById("zone");

const assignmentSlot = document.getElementById("assignmentSlot");
const assignmentVehicle = document.getElementById("assignmentVehicle");

const slotMessage = document.getElementById("slotMessage");
const assignmentMessage = document.getElementById("assignmentMessage");

const slotTable = document.getElementById("slotTable");

const totalCount = document.getElementById("totalCount");
const availableCount = document.getElementById("availableCount");
const occupiedCount = document.getElementById("occupiedCount");

const refreshSlotsButton = document.getElementById("refreshSlots");
const registerSlotButton = document.getElementById("registerSlotButton");
const assignButton = document.getElementById("assignButton");


// API REQUEST FUNCTION
async function apiRequest(endpoint, options = {}) {

    const config = {
        ...options,
        headers: {
            ...(options.body ? {
                "Content-Type": "application/json"
            } : {}),
            ...options.headers
        }
    };

    const response = await fetch(`${API_URL}${endpoint}`, config);

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(
            data.detail || data.message || `HTTP Error ${response.status}`
        );
    }

    return data;
}


// REGISTER PARKING SLOT
slotForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const slotNumber = slotNumberInput.value.trim().toUpperCase();
    const zone = zoneInput.value.trim() || null;

    registerSlotButton.disabled = true;
    registerSlotButton.textContent = "Registering...";

    try {

        const result = await apiRequest("/yard/slots", {
            method: "POST",
            body: JSON.stringify({
                slot_number: slotNumber,
                zone: zone
            })
        });

        showMessage(
            slotMessage,
            result.message || "Slot registered successfully.",
            "green"
        );

        slotForm.reset();

        await refreshYardData();

    } catch (error) {

        showMessage(slotMessage, error.message, "red");

    } finally {

        registerSlotButton.disabled = false;
        registerSlotButton.textContent = "Register Slot";
    }
});


// LOAD ALL PARKING SLOTS
async function loadAllSlots() {

    const data = await apiRequest("/yard/slots");

    return Array.isArray(data) ? data : data.slots || [];
}


// LOAD AVAILABLE PARKING SLOTS
async function loadAvailableSlots() {

    const data = await apiRequest("/yard/slots/available");

    return Array.isArray(data) ? data : data.slots || [];
}


// LOAD REGISTERED VEHICLES
async function loadVehicles() {

    const data = await apiRequest("/vehicles/");

    if (Array.isArray(data)) {
        return data;
    }

    return data.vehicles || data.items || [];
}


// POPULATE ASSIGNMENT DROPDOWNS
async function loadAssignmentOptions() {

    assignmentSlot.innerHTML =
        '<option value="">Select Available Slot</option>';

    assignmentVehicle.innerHTML =
        '<option value="">Select Vehicle</option>';

    try {

        const [slots, vehicles] = await Promise.all([
            loadAvailableSlots(),
            loadVehicles()
        ]);

        slots.forEach(function (slot) {

            const option = document.createElement("option");

            option.value = slot.slot_number;
            option.textContent =
                `${slot.slot_number} - ${slot.zone || "No Zone"}`;

            assignmentSlot.appendChild(option);
        });

        vehicles.forEach(function (vehicle) {

            const option = document.createElement("option");

            option.value = vehicle.id;

            option.textContent =
                vehicle.registration_number || `Vehicle ID: ${vehicle.id}`;

            assignmentVehicle.appendChild(option);
        });

        if (slots.length === 0) {
            assignmentSlot.innerHTML =
                '<option value="">No available slots</option>';
        }

        if (vehicles.length === 0) {
            assignmentVehicle.innerHTML =
                '<option value="">No registered vehicles</option>';
        }

    } catch (error) {

        assignmentSlot.innerHTML =
            '<option value="">Unable to load slots</option>';

        assignmentVehicle.innerHTML =
            '<option value="">Unable to load vehicles</option>';

        showMessage(assignmentMessage, error.message, "red");
    }
}


// ASSIGN VEHICLE TO SLOT
assignmentForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const slotNumber = assignmentSlot.value;
    const vehicleId = Number(assignmentVehicle.value);

    if (!slotNumber || !vehicleId) {
        showMessage(
            assignmentMessage,
            "Please select both a slot and a vehicle.",
            "red"
        );
        return;
    }

    assignButton.disabled = true;
    assignButton.textContent = "Assigning...";

    try {

        const result = await apiRequest("/yard/assign", {
            method: "POST",
            body: JSON.stringify({
                slot_number: slotNumber,
                vehicle_id: vehicleId
            })
        });

        showMessage(
            assignmentMessage,
            result.message || "Vehicle assigned successfully.",
            "green"
        );

        assignmentForm.reset();

        await refreshYardData();

    } catch (error) {

        showMessage(assignmentMessage, error.message, "red");

    } finally {

        assignButton.disabled = false;
        assignButton.textContent = "Assign Parking Slot";
    }
});


// RELEASE PARKING SLOT
async function releaseSlot(slotNumber, button) {

    const confirmed = window.confirm(
        `Are you sure you want to release slot ${slotNumber}?`
    );

    if (!confirmed) {
        return;
    }

    button.disabled = true;
    button.textContent = "Releasing...";

    try {

        const result = await apiRequest(
            `/yard/release/${encodeURIComponent(slotNumber)}`,
            {
                method: "POST"
            }
        );

        showMessage(
            assignmentMessage,
            result.message || "Parking slot released successfully.",
            "green"
        );

        await refreshYardData();

    } catch (error) {

        showMessage(assignmentMessage, error.message, "red");

        button.disabled = false;
        button.textContent = "Release Slot";
    }
}


// DISPLAY ALL PARKING SLOTS
async function displaySlots() {

    slotTable.innerHTML = `
        <tr>
            <td colspan="6">Loading parking slots...</td>
        </tr>
    `;

    try {

        const slots = await loadAllSlots();

        totalCount.textContent = slots.length;

        const available = slots.filter(
            slot => slot.status === "Available" &&
                    slot.assigned_vehicle_id == null
        );

        const occupied = slots.filter(
            slot => slot.status === "Occupied" ||
                    slot.assigned_vehicle_id != null
        );

        availableCount.textContent = available.length;
        occupiedCount.textContent = occupied.length;

        if (slots.length === 0) {

            slotTable.innerHTML = `
                <tr>
                    <td colspan="6">No parking slots registered.</td>
                </tr>
            `;

            return;
        }

        slotTable.innerHTML = "";

        slots.forEach(function (slot) {

            const row = document.createElement("tr");

            const values = [
                slot.slot_number || "N/A",
                slot.zone || "N/A",
                slot.assigned_vehicle_id ?? "Not Assigned",
                slot.status || "Unknown",
                formatDate(slot.assigned_at)
            ];

            values.forEach(function (value) {

                const cell = document.createElement("td");
                cell.textContent = value;
                row.appendChild(cell);
            });

            const actionCell = document.createElement("td");

            if (slot.assigned_vehicle_id != null) {

                const releaseButton = document.createElement("button");

                releaseButton.type = "button";
                releaseButton.textContent = "Release Slot";

                releaseButton.addEventListener("click", function () {
                    releaseSlot(slot.slot_number, releaseButton);
                });

                actionCell.appendChild(releaseButton);

            } else {

                actionCell.textContent = "Available";
            }

            row.appendChild(actionCell);
            slotTable.appendChild(row);
        });

    } catch (error) {

        slotTable.innerHTML = `
            <tr>
                <td colspan="6">${escapeHTML(error.message)}</td>
            </tr>
        `;

        totalCount.textContent = "—";
        availableCount.textContent = "—";
        occupiedCount.textContent = "—";
    }
}


// FORMAT DATE
function formatDate(dateValue) {

    if (!dateValue) {
        return "—";
    }

    const date = new Date(dateValue);

    if (Number.isNaN(date.getTime())) {
        return "—";
    }

    return date.toLocaleString("en-IN", {
        timeZone: "Asia/Kolkata"
    });
}


// DISPLAY MESSAGES
function showMessage(element, message, color) {

    element.textContent = message;
    element.style.color = color;
}


// ESCAPE ERROR TEXT
function escapeHTML(value) {

    return String(value).replace(/[&<>"']/g, function (character) {

        return {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        }[character];
    });
}


// REFRESH ALL YARD DATA
async function refreshYardData() {

    await Promise.all([
        displaySlots(),
        loadAssignmentOptions()
    ]);
}


// REFRESH BUTTON
refreshSlotsButton.addEventListener("click", refreshYardData);


// INITIAL PAGE LOAD
document.addEventListener("DOMContentLoaded", refreshYardData);
