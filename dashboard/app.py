
import streamlit as st
import requests
import pandas as pd
from datetime import datetime

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="SmartGate Dashboard",
    page_icon="🚛",
    layout="wide"
)

API_BASE_URL = "http://127.0.0.1:8000"

st.title("🚛 SmartGate - Yard Management Dashboard")
st.caption("AI-powered gate automation and yard operations")

if "registration_plate" not in st.session_state:
    st.session_state.registration_plate = ""

if "ocr_result" not in st.session_state:
    st.session_state.ocr_result = None

if "ocr_review_pending" not in st.session_state:
    st.session_state.ocr_review_pending = False


# ==========================================
# 2. API HELPER FUNCTIONS
# ==========================================

def api_get(endpoint):
    try:
        response = requests.get(
            f"{API_BASE_URL}{endpoint}",
            timeout=15
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as error:
        st.error(f"GET {endpoint} failed: {error}")
        return None


def api_post(endpoint, payload=None):
    try:
        response = requests.post(
            f"{API_BASE_URL}{endpoint}",
            json=payload,
            timeout=30
        )

        if response.ok:
            return response.json() if response.content else {}

        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text

        st.error(f"Request failed ({response.status_code}): {detail}")
        return None

    except requests.exceptions.RequestException as error:
        st.error(f"POST {endpoint} failed: {error}")
        return None


def extract_records(data, possible_keys=None):
    if data is None:
        return None

    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        for key in possible_keys or []:
            if isinstance(data.get(key), list):
                return data[key]

    return []


def get_vehicle_number(record, vehicle_map):
    # Direct registration number, if API provides it.
    number = record.get("registration_number")

    if number:
        return number

    # Nested vehicle object, if available.
    vehicle = record.get("vehicle")

    if isinstance(vehicle, dict):
        number = vehicle.get("registration_number")

        if number:
            return number

    # Resolve vehicle_id using the Vehicles API.
    vehicle_id = record.get("vehicle_id")

    if vehicle_id is not None:
        return vehicle_map.get(vehicle_id, "Unknown")

    return "Unknown"


def get_timestamp(value):
    if not value:
        return "Not available"

    return str(value)


# ==========================================
# 3. SIDEBAR
# ==========================================

st.sidebar.title("SmartGate Controls")
st.sidebar.write("Backend API")
st.sidebar.code(API_BASE_URL)

if st.sidebar.button("🔄 Refresh Dashboard", use_container_width=True):
    st.rerun()

st.sidebar.divider()
st.sidebar.caption("SmartGate Yard Management System")


# ==========================================
# 4. FETCH BACKEND DATA
# ==========================================

vehicles_data = api_get("/vehicles/")
history_data = api_get("/gate/history")
active_data = api_get("/gate/active")
slots_data = api_get("/yard/slots/available")

vehicles = extract_records(
    vehicles_data,
    ["vehicles", "data"]
)

history = extract_records(
    history_data,
    ["records", "history", "gate_records"]
)

active_vehicles = extract_records(
    active_data,
    ["vehicles", "records", "active_vehicles"]
)

available_slots = extract_records(
    slots_data,
    ["slots", "available_slots", "records"]
)


# ==========================================
# 5. CREATE VEHICLE ID LOOKUP
# ==========================================

vehicle_map = {}

if vehicles:
    for vehicle in vehicles:
        vehicle_id = vehicle.get("id")
        registration_number = vehicle.get("registration_number")

        if vehicle_id is not None and registration_number:
            vehicle_map[vehicle_id] = registration_number


# ==========================================
# 6. OCR IMAGE RECOGNITION
# ==========================================

st.divider()
st.header("📷 Truck Number Plate Recognition")

uploaded_image = st.file_uploader(
    "Upload truck image",
    type=["jpg", "jpeg", "png", "webp"],
    key="truck_image"
)

if uploaded_image is not None:

    st.image(
        uploaded_image,
        caption="Uploaded truck image",
        width=350
    )

    if st.button("🔍 Recognize Number Plate", type="primary"):

        try:
            with st.spinner("Running YOLO detection and PaddleOCR..."):

                files = {
                    "file": (
                        uploaded_image.name,
                        uploaded_image.getvalue(),
                        uploaded_image.type
                    )
                }

                response = requests.post(
                    f"{API_BASE_URL}/vision/predict",
                    files=files,
                    timeout=180
                )

                if response.ok:
                    result = response.json()

                    st.session_state.ocr_result = result
                    st.session_state.ocr_review_pending = (
                        result.get("review_required", True)
                    )

                    st.rerun()

                else:
                    try:
                        detail = response.json().get(
                            "detail",
                            response.text
                        )
                    except ValueError:
                        detail = response.text

                    st.error(f"OCR failed: {detail}")

        except requests.exceptions.RequestException as error:
            st.error(f"Vision API error: {error}")


# Display OCR result.
ocr_result = st.session_state.ocr_result

if ocr_result:

    st.subheader("Recognition Result")

    result_col1, result_col2, result_col3 = st.columns(3)

    with result_col1:
        st.metric(
            "Registration Number",
            ocr_result.get("registration_number") or "Not detected"
        )

    with result_col2:
        st.metric(
            "OCR Confidence",
            f"{ocr_result.get('confidence', 0) * 100:.2f}%"
        )

    with result_col3:
        st.metric(
            "Validation",
            "Valid" if ocr_result.get("is_valid") else "Review Required"
        )

    if ocr_result.get("review_required"):
        st.warning(
            "Manual verification is required. Check the detected "
            "registration number before registering the vehicle."
        )
    else:
        st.success("Number plate passed validation.")

    if st.button("Use Recognized Number for Registration"):
        recognized_number = ocr_result.get("registration_number", "")

        if recognized_number:
            st.session_state.registration_plate = recognized_number
            st.rerun()
        else:
            st.error("No registration number was recognized.")


# ==========================================
# 7. VEHICLE REGISTRATION
# ==========================================

st.divider()
st.header("🚛 Vehicle Registration")

with st.form("vehicle_registration_form"):

    registration_number = st.text_input(
        "Vehicle Registration Number",
        key="registration_plate",
        placeholder="Example: TN01AB1234"
    )

    vehicle_type = st.selectbox(
        "Vehicle Type",
        ["Truck", "Trailer", "Container", "Other"]
    )

    owner_name = st.text_input(
        "Owner Name",
        placeholder="Enter vehicle owner name"
    )

    register_button = st.form_submit_button(
        "Register Vehicle",
        type="primary"
    )

    if register_button:

        if not registration_number.strip():
            st.error("Enter a vehicle registration number.")

        else:
            payload = {
                "registration_number": registration_number.strip().upper(),
                "vehicle_type": vehicle_type,
                "owner_name": owner_name.strip()
            }

            result = api_post("/vehicles/", payload)

            if result is not None:
                st.success(
                    f"Vehicle {registration_number.upper()} registered successfully!"
                )
                st.rerun()


# ==========================================
# 8. GATE ENTRY AND EXIT
# ==========================================

st.divider()
st.header("🚦 Gate Operations")

entry_col, exit_col = st.columns(2)

with entry_col:

    st.subheader("Gate Entry")

    with st.form("gate_entry_form"):

        entry_number = st.text_input(
            "Vehicle Number",
            placeholder="TN01AB1234",
            key="entry_number"
        )

        entry_button = st.form_submit_button(
            "Record Gate Entry",
            type="primary"
        )

        if entry_button:

            if not entry_number.strip():
                st.error("Enter vehicle registration number.")

            else:
                result = api_post(
                    "/gate/entry",
                    {
                        "registration_number": entry_number.strip().upper()
                    }
                )

                if result is not None:
                    st.success(
                        f"Gate entry recorded for {entry_number.upper()}."
                    )
                    st.rerun()


with exit_col:

    st.subheader("Gate Exit")

    with st.form("gate_exit_form"):

        exit_number = st.text_input(
            "Vehicle Number",
            placeholder="TN01AB1234",
            key="exit_number"
        )

        exit_button = st.form_submit_button(
            "Record Gate Exit",
            type="primary"
        )

        if exit_button:

            if not exit_number.strip():
                st.error("Enter vehicle registration number.")

            else:
                result = api_post(
                    "/gate/exit",
                    {
                        "registration_number": exit_number.strip().upper()
                    }
                )

                if result is not None:
                    st.success(
                        f"Gate exit recorded for {exit_number.upper()}."
                    )
                    st.rerun()


# ==========================================
# 9. DASHBOARD METRICS
# ==========================================

st.divider()
st.header("📊 Gate and Yard Overview")

total_entries = len(history) if history is not None else None

currently_inside = (
    len(active_vehicles)
    if active_vehicles is not None
    else None
)

completed_exits = None

if history is not None:
    completed_exits = sum(
        1 for record in history
        if record.get("status") == "Exited"
        or record.get("exit_time") is not None
    )

available_slot_count = (
    len(available_slots)
    if available_slots is not None
    else None
)

pending_verification = (
    int(st.session_state.ocr_review_pending)
    if ocr_result
    else "Not tracked"
)

metric1, metric2, metric3 = st.columns(3)

metric1.metric(
    "Total Truck Entries",
    total_entries if total_entries is not None else "Unavailable"
)

metric2.metric(
    "Trucks Currently Inside",
    currently_inside if currently_inside is not None else "Unavailable"
)

metric3.metric(
    "Completed Exits",
    completed_exits if completed_exits is not None else "Unavailable"
)

metric4, metric5, metric6 = st.columns(3)

metric4.metric(
    "Pending Manual Verification",
    pending_verification
)

metric5.metric(
    "Available Parking Slots",
    available_slot_count if available_slot_count is not None else "Unavailable"
)

metric6.metric(
    "Registered Vehicles",
    len(vehicles) if vehicles is not None else "Unavailable"
)


# ==========================================
# 10. RECENT GATE ACTIVITY
# ==========================================

st.divider()
st.header("📋 Recent Gate Activity")

if history is None:
    st.warning("Could not load gate history.")

elif not history:
    st.info("No gate activity available.")

else:

    recent_rows = []

    for record in history[-10:][::-1]:

        recent_rows.append({
            "Vehicle Number": get_vehicle_number(record, vehicle_map),
            "Entry Time": get_timestamp(record.get("entry_time")),
            "Exit Time": get_timestamp(record.get("exit_time")),
            "Status": record.get("status", "Unknown"),
            "Driver ID": record.get("driver_id") or "Not assigned",
            "Shipment ID": record.get("shipment_id") or "Not assigned"
        })

    st.dataframe(
        pd.DataFrame(recent_rows),
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 11. CURRENTLY INSIDE VEHICLES
# ==========================================

st.divider()
st.header("🚚 Trucks Currently Inside the Yard")

if active_vehicles is None:
    st.warning("Could not load active vehicles.")

elif not active_vehicles:
    st.success("No trucks are currently inside the yard.")

else:

    active_rows = []

    for record in active_vehicles:
        active_rows.append({
            "Vehicle Number": get_vehicle_number(record, vehicle_map),
            "Entry Time": get_timestamp(record.get("entry_time")),
            "Status": record.get("status", "Inside")
        })

    st.dataframe(
        pd.DataFrame(active_rows),
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 12. AVAILABLE PARKING SLOTS
# ==========================================

st.divider()
st.header("🅿️ Available Parking Slots")

if available_slots is None:
    st.warning("Could not load parking slots.")

elif not available_slots:
    st.info("No available parking slots.")

else:

    slot_rows = []

    for slot in available_slots:
        slot_rows.append({
            "Slot Number": slot.get("slot_number", "Unknown"),
            "Zone": slot.get("zone", "Unknown"),
            "Status": slot.get("status", "Available")
        })

    st.dataframe(
        pd.DataFrame(slot_rows),
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 13. FOOTER
# ==========================================

st.divider()

st.caption(
    "SmartGate - AI Powered Gate Automation and Yard Management System"
)

st.caption(
    f"Last refresh: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}"
)
