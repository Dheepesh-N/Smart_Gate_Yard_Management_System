
const API_URL = "http://127.0.0.1:8000";

// DASHBOARD ELEMENTS
const apiStatus = document.getElementById("apiStatus");
const dashboardMessage = document.getElementById("dashboardMessage");
const refreshButton = document.getElementById("refreshDashboard");
const recentGateTable = document.getElementById("recentGateTable");


// CHECK REQUIRED HTML ELEMENTS
function checkDashboardElements() {

    const requiredElements = {
        apiStatus,
        dashboardMessage,
        refreshButton,
        recentGateTable
    };

    const missing = Object.entries(requiredElements)
        .filter(([id, element]) => !element)
        .map(([id]) => id);

    if (missing.length > 0) {
        console.error("Missing dashboard HTML elements:", missing);
        return false;
    }

    return true;
}


// GET API DATA
async function getAPIData(endpoint) {

    const response = await fetch(`${API_URL}${endpoint}`);

    if (!response.ok) {
        throw new Error(`API error ${response.status}: ${endpoint}`);
    }

    return await response.json();
}


// EXTRACT LIST FROM API RESPONSE
function extractList(data, possibleKeys = []) {

    if (Array.isArray(data)) {
        return data;
    }

    for (const key of possibleKeys) {

        if (Array.isArray(data?.[key])) {
            return data[key];
        }
    }

    return [];
}


// UPDATE DASHBOARD NUMBERS
function updateNumber(elementId, value) {

    const element = document.getElementById(elementId);

    if (element) {
        element.textContent = value;
    }
}


// LOAD VEHICLE STATISTICS
async function loadVehicleStatistics() {

    const data = await getAPIData("/vehicles/");

    const vehicles = extractList(data, [
        "vehicles",
        "items"
    ]);

    updateNumber("totalVehicles", vehicles.length);
}


// LOAD GATE STATISTICS
async function loadGateStatistics() {

    const data = await getAPIData("/gate/active");

    const activeVehicles = extractList(data, [
        "active_records",
        "active_vehicles",
        "records",
        "vehicles"
    ]);

    updateNumber("trucksInside", activeVehicles.length);
}


// LOAD SHIPMENT STATISTICS
async function loadShipmentStatistics() {

    const data = await getAPIData("/shipments/");

    const shipments = extractList(data, [
        "shipments",
        "items"
    ]);

    const total = data.total_shipments ?? shipments.length;

    updateNumber("totalShipments", total);
}


// LOAD YARD STATISTICS
async function loadYardStatistics() {

    const data = await getAPIData("/yard/slots");

    const slots = extractList(data, ["slots"]);

    const available = slots.filter(slot =>
        slot.status === "Available" &&
        slot.assigned_vehicle_id == null
    );

    const occupied = slots.filter(slot =>
        slot.status === "Occupied" ||
        slot.assigned_vehicle_id != null
    );

    updateNumber("totalSlots", slots.length);
    updateNumber("availableSlots", available.length);
    updateNumber("occupiedSlots", occupied.length);
}


// FORMAT DATE
function formatDate(value) {

    if (!value) {
        return "—";
    }

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) {
        return "—";
    }

    return date.toLocaleString("en-IN", {
        timeZone: "Asia/Kolkata"
    });
}


// LOAD RECENT GATE ACTIVITY
async function loadRecentGateActivity() {

    const data = await getAPIData("/gate/history");

    const records = extractList(data, [
        "history",
        "records",
        "gate_records"
    ]);

    recentGateTable.innerHTML = "";

    if (records.length === 0) {

        recentGateTable.innerHTML = `
            <tr>
                <td colspan="4">No gate activity available.</td>
            </tr>
        `;

        return;
    }

    // LATEST RECORDS FIRST
    const recentRecords = [...records].reverse().slice(0, 10);

    recentRecords.forEach(record => {

        const row = document.createElement("tr");

        const vehicleCell = document.createElement("td");

        vehicleCell.textContent =
            record.registration_number ||
            record.vehicle?.registration_number ||
            record.vehicle_id ||
            "N/A";

        const entryCell = document.createElement("td");

        entryCell.textContent = formatDate(
            record.entry_time || record.entry_timestamp
        );

        const exitCell = document.createElement("td");

        exitCell.textContent = formatDate(
            record.exit_time || record.exit_timestamp
        );

        const statusCell = document.createElement("td");

        statusCell.textContent =
            record.status ||
            (
                record.exit_time || record.exit_timestamp
                    ? "Exited"
                    : "Inside"
            );

        row.appendChild(vehicleCell);
        row.appendChild(entryCell);
        row.appendChild(exitCell);
        row.appendChild(statusCell);

        recentGateTable.appendChild(row);
    });
}


// LOAD COMPLETE DASHBOARD
async function loadDashboard() {

    if (!checkDashboardElements()) {
        return;
    }

    refreshButton.disabled = true;
    refreshButton.textContent = "Refreshing...";

    dashboardMessage.textContent = "";
    apiStatus.textContent = "Checking backend...";
    apiStatus.style.color = "#64748b";

    // RESET STATISTICS
    [
        "totalVehicles",
        "trucksInside",
        "totalShipments",
        "availableSlots",
        "totalSlots",
        "occupiedSlots"
    ].forEach(id => updateNumber(id, "Loading..."));

    const tasks = [
        loadVehicleStatistics,
        loadGateStatistics,
        loadShipmentStatistics,
        loadYardStatistics,
        loadRecentGateActivity
    ];

    const results = await Promise.allSettled(
        tasks.map(task => task())
    );

    const successful = results.filter(
        result => result.status === "fulfilled"
    ).length;

    const failed = results.length - successful;

    if (successful === tasks.length) {

        apiStatus.textContent = "Connected";
        apiStatus.style.color = "green";

        dashboardMessage.textContent =
            "All dashboard modules updated successfully.";

    } else if (successful > 0) {

        apiStatus.textContent = "Partially Connected";
        apiStatus.style.color = "orange";

        dashboardMessage.textContent =
            `${successful} modules updated. ${failed} module(s) failed.`;

        results.forEach((result, index) => {

            if (result.status === "rejected") {

                console.error(
                    `Dashboard task ${index + 1} failed:`,
                    result.reason
                );
            }
        });

    } else {

        apiStatus.textContent = "Disconnected";
        apiStatus.style.color = "red";

        dashboardMessage.textContent =
            "Unable to load dashboard. Check that FastAPI is running.";

        console.error("Dashboard API requests failed:", results);
    }

    refreshButton.disabled = false;
    refreshButton.textContent = "↻ Refresh Dashboard";
}


// REFRESH BUTTON
if (refreshButton) {
    refreshButton.addEventListener("click", loadDashboard);
}


// INITIAL DASHBOARD LOAD
loadDashboard();
