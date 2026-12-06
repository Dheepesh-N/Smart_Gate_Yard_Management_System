
(() => {
    const API_URL = "http://127.0.0.1:8000";

    const entryForm = document.getElementById("entryForm");
    const exitForm = document.getElementById("exitForm");

    const entryInput = document.getElementById("entryRegistration");
    const exitInput = document.getElementById("exitRegistration");

    const entryMessage = document.getElementById("entryMessage");
    const exitMessage = document.getElementById("exitMessage");

    const entryButton = document.getElementById("entryButton");
    const exitButton = document.getElementById("exitButton");

    const activeTable = document.getElementById("activeTable");
    const historyTable = document.getElementById("historyTable");
    const refreshButton = document.getElementById("refreshActive");

    // Stores vehicle ID and registration number mapping.
    let vehicleMap = {};

    // API request helper.
    async function apiRequest(endpoint, options = {}) {
        const response = await fetch(`${API_URL}${endpoint}`, {
            ...options,
            headers: {
                "Content-Type": "application/json",
                ...options.headers
            }
        });

        const data = await response.json().catch(() => ({}));

        if (!response.ok) {
            throw new Error(
                data.detail || `Request failed: ${response.status}`
            );
        }

        return data;
    }

    // Display messages.
    function showMessage(element, message, success = false) {
        element.textContent = message;
        element.style.color = success ? "green" : "red";
    }

    // Format timestamps in Indian date/time format.
    function formatDateTime(value) {
        if (!value) return "Not exited";

        const date = new Date(value);

        if (Number.isNaN(date.getTime())) {
            return value;
        }

        return date.toLocaleString("en-IN", {
            timeZone: "Asia/Kolkata",
            day: "2-digit",
            month: "short",
            year: "numeric",
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit",
            hour12: true
        });
    }

    // Load registered vehicles.
    async function loadVehicles() {
        const data = await apiRequest("/vehicles/");

        const vehicles = Array.isArray(data)
            ? data
            : data.vehicles || [];

        vehicleMap = {};

        vehicles.forEach(vehicle => {
            vehicleMap[vehicle.id] = vehicle.registration_number;
        });
    }

    // Get registration number from vehicle ID.
    function getRegistrationNumber(vehicleId) {
        return vehicleMap[vehicleId] || `Vehicle ID: ${vehicleId}`;
    }

    // Create table cells safely.
    function addCell(row, value) {
        const cell = document.createElement("td");
        cell.textContent = value ?? "-";
        row.appendChild(cell);
    }

    // Load trucks currently inside the yard.
    async function loadActiveVehicles() {
        activeTable.innerHTML = "";

        try {
            const records = await apiRequest("/gate/active");

            if (!Array.isArray(records) || records.length === 0) {
                activeTable.innerHTML = `
                    <tr>
                        <td colspan="3">No trucks currently inside.</td>
                    </tr>
                `;
                return;
            }

            records.forEach(record => {
                const row = document.createElement("tr");

                addCell(
                    row,
                    getRegistrationNumber(record.vehicle_id)
                );

                addCell(row, formatDateTime(record.entry_time));
                addCell(row, record.status);

                activeTable.appendChild(row);
            });

        } catch (error) {
            activeTable.innerHTML = `
                <tr>
                    <td colspan="3">Failed to load active trucks.</td>
                </tr>
            `;
            console.error("Active vehicles error:", error);
        }
    }

    // Load complete gate history.
    async function loadGateHistory() {
        historyTable.innerHTML = "";

        try {
            const records = await apiRequest("/gate/history");

            if (!Array.isArray(records) || records.length === 0) {
                historyTable.innerHTML = `
                    <tr>
                        <td colspan="4">No gate history available.</td>
                    </tr>
                `;
                return;
            }

            records.forEach(record => {
                const row = document.createElement("tr");

                addCell(
                    row,
                    getRegistrationNumber(record.vehicle_id)
                );

                addCell(row, formatDateTime(record.entry_time));
                addCell(row, formatDateTime(record.exit_time));
                addCell(row, record.status);

                historyTable.appendChild(row);
            });

        } catch (error) {
            historyTable.innerHTML = `
                <tr>
                    <td colspan="4">Failed to load gate history.</td>
                </tr>
            `;
            console.error("Gate history error:", error);
        }
    }

    // Refresh both tables.
    async function refreshGateData() {
        try {
            await loadVehicles();
        } catch (error) {
            console.error("Vehicle loading error:", error);
        }

        await Promise.all([
            loadActiveVehicles(),
            loadGateHistory()
        ]);
    }

    // Record truck entry.
    entryForm.addEventListener("submit", async event => {
        event.preventDefault();

        const registrationNumber = entryInput.value
            .trim()
            .toUpperCase();

        if (!registrationNumber) {
            showMessage(entryMessage, "Enter vehicle number.");
            return;
        }

        entryButton.disabled = true;
        entryButton.textContent = "Processing...";

        try {
            await apiRequest("/gate/entry", {
                method: "POST",
                body: JSON.stringify({
                    registration_number: registrationNumber
                })
            });

            showMessage(
                entryMessage,
                `${registrationNumber} entry recorded successfully!`,
                true
            );

            entryForm.reset();

            await refreshGateData();

        } catch (error) {
            showMessage(entryMessage, error.message);
        } finally {
            entryButton.disabled = false;
            entryButton.textContent = "Record Entry";
        }
    });

    // Record truck exit.
    exitForm.addEventListener("submit", async event => {
        event.preventDefault();

        const registrationNumber = exitInput.value
            .trim()
            .toUpperCase();

        if (!registrationNumber) {
            showMessage(exitMessage, "Enter vehicle number.");
            return;
        }

        exitButton.disabled = true;
        exitButton.textContent = "Processing...";

        try {
            await apiRequest("/gate/exit", {
                method: "POST",
                body: JSON.stringify({
                    registration_number: registrationNumber
                })
            });

            showMessage(
                exitMessage,
                `${registrationNumber} exit recorded successfully!`,
                true
            );

            exitForm.reset();

            await refreshGateData();

        } catch (error) {
            showMessage(exitMessage, error.message);
        } finally {
            exitButton.disabled = false;
            exitButton.textContent = "Record Exit";
        }
    });

    // Manual refresh.
    refreshButton.addEventListener("click", refreshGateData);

    // Initial page loading.
    refreshGateData();

})();
