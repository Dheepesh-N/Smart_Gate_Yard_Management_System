
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src.backend.main import app
from src.backend.database import Base, get_db
from src.backend import models
from src.backend.models import (
    Vehicle,
    Driver,
    Shipment,
    GateRecord,
)


# ==========================================
# 1. TEMPORARY TEST DATABASE
# ==========================================

@pytest.fixture
def test_db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    Base.metadata.create_all(bind=engine)

    yield TestingSessionLocal

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


# ==========================================
# 2. FASTAPI TEST CLIENT
# ==========================================

@pytest.fixture
def client(test_db):

    def override_get_db():
        db = test_db()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


# ==========================================
# 3. VEHICLE REGISTRATION TESTS
# ==========================================

def test_vehicle_registration(client):
    response = client.post(
        "/vehicles/",
        json={
            "registration_number": "TN01AB1234",
            "vehicle_type": "Truck",
            "owner_name": "Test Owner"
        }
    )

    assert response.status_code == 201
    assert response.json()["registration_number"] == "TN01AB1234"


def test_get_all_vehicles(client):
    client.post(
        "/vehicles/",
        json={"registration_number": "TN01AB1234"}
    )

    response = client.get("/vehicles/")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_vehicle_by_id(client):
    create_response = client.post(
        "/vehicles/",
        json={"registration_number": "TN01AB1234"}
    )

    vehicle_id = create_response.json()["id"]

    response = client.get(f"/vehicles/{vehicle_id}")

    assert response.status_code == 200
    assert response.json()["registration_number"] == "TN01AB1234"


# ==========================================
# 4. INVALID VEHICLE REQUESTS
# ==========================================

def test_invalid_vehicle_registration(client):
    response = client.post(
        "/vehicles/",
        json={"registration_number": "TN1"}
    )

    assert response.status_code == 422


def test_duplicate_vehicle_registration(client):
    payload = {
        "registration_number": "TN01AB1234"
    }

    first_response = client.post("/vehicles/", json=payload)
    second_response = client.post("/vehicles/", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_vehicle_not_found(client):
    response = client.get("/vehicles/9999")

    assert response.status_code == 404


# ==========================================
# 5. GATE ENTRY TESTS
# ==========================================

def test_gate_entry(client):
    client.post(
        "/vehicles/",
        json={"registration_number": "TN01AB1234"}
    )

    response = client.post(
        "/gate/entry",
        json={"registration_number": "TN01AB1234"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "Inside"
    assert response.json()["exit_time"] is None


def test_duplicate_gate_entry(client):
    client.post(
        "/vehicles/",
        json={"registration_number": "TN01AB1234"}
    )

    first_response = client.post(
        "/gate/entry",
        json={"registration_number": "TN01AB1234"}
    )

    second_response = client.post(
        "/gate/entry",
        json={"registration_number": "TN01AB1234"}
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 409


def test_gate_entry_vehicle_not_registered(client):
    response = client.post(
        "/gate/entry",
        json={"registration_number": "TN01AB9999"}
    )

    assert response.status_code == 404


# ==========================================
# 6. GATE EXIT TESTS
# ==========================================

def test_gate_exit(client):
    client.post(
        "/vehicles/",
        json={"registration_number": "TN01AB1234"}
    )

    client.post(
        "/gate/entry",
        json={"registration_number": "TN01AB1234"}
    )

    response = client.post(
        "/gate/exit",
        json={"registration_number": "TN01AB1234"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "Exited"
    assert response.json()["exit_time"] is not None


def test_gate_exit_without_entry(client):
    client.post(
        "/vehicles/",
        json={"registration_number": "TN01AB1234"}
    )

    response = client.post(
        "/gate/exit",
        json={"registration_number": "TN01AB1234"}
    )

    assert response.status_code == 404


# ==========================================
# 7. DATABASE UPDATE VERIFICATION
# ==========================================

def test_database_updates_after_gate_entry(client, test_db):
    client.post(
        "/vehicles/",
        json={"registration_number": "TN01AB1234"}
    )

    client.post(
        "/gate/entry",
        json={"registration_number": "TN01AB1234"}
    )

    with test_db() as db:
        vehicle = db.scalar(
            select(Vehicle).where(
                Vehicle.registration_number == "TN01AB1234"
            )
        )

        record = db.scalar(
            select(GateRecord).where(
                GateRecord.vehicle_id == vehicle.id
            )
        )

        assert vehicle is not None
        assert record is not None
        assert record.status == "Inside"
        assert record.exit_time is None


def test_database_updates_after_gate_exit(client, test_db):
    client.post(
        "/vehicles/",
        json={"registration_number": "TN01AB1234"}
    )

    client.post(
        "/gate/entry",
        json={"registration_number": "TN01AB1234"}
    )

    client.post(
        "/gate/exit",
        json={"registration_number": "TN01AB1234"}
    )

    with test_db() as db:
        record = db.scalar(select(GateRecord))

        assert record is not None
        assert record.status == "Exited"
        assert record.exit_time is not None


# ==========================================
# 8. ACTIVE VEHICLE AND HISTORY TESTS
# ==========================================

def test_active_vehicles(client):
    client.post(
        "/vehicles/",
        json={"registration_number": "TN01AB1234"}
    )

    client.post(
        "/gate/entry",
        json={"registration_number": "TN01AB1234"}
    )

    response = client.get("/gate/active")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "Inside"


def test_gate_history(client):
    client.post(
        "/vehicles/",
        json={"registration_number": "TN01AB1234"}
    )

    client.post(
        "/gate/entry",
        json={"registration_number": "TN01AB1234"}
    )

    response = client.get("/gate/history")

    assert response.status_code == 200
    assert len(response.json()) == 1


# ==========================================
# 9. SHIPMENT REGISTRATION TESTS
# ==========================================

def test_register_shipment(client):
    response = client.post(
        "/shipments/",
        json={
            "reference_number": "SG-TEST-001",
            "origin": "Chennai",
            "destination": "Bengaluru"
        }
    )

    assert response.status_code == 200

    shipment = response.json()["shipment"]

    assert shipment["reference_number"] == "SG-TEST-001"
    assert shipment["origin"] == "Chennai"
    assert shipment["destination"] == "Bengaluru"


def test_get_all_shipments(client):
    client.post(
        "/shipments/",
        json={"reference_number": "SG-TEST-002"}
    )

    response = client.get("/shipments/")

    assert response.status_code == 200
    assert response.json()["total_shipments"] == 1
    assert len(response.json()["shipments"]) == 1


def test_get_single_shipment(client):
    create_response = client.post(
        "/shipments/",
        json={"reference_number": "SG-TEST-003"}
    )

    shipment_id = create_response.json()["shipment"]["id"]

    response = client.get(f"/shipments/{shipment_id}")

    assert response.status_code == 200
    assert response.json()["reference_number"] == "SG-TEST-003"


def test_duplicate_shipment(client):
    payload = {
        "reference_number": "SG-DUPLICATE-001"
    }

    client.post("/shipments/", json=payload)

    response = client.post("/shipments/", json=payload)

    assert response.status_code == 400


def test_shipment_not_found(client):
    response = client.get("/shipments/999999")

    assert response.status_code == 404


# ==========================================
# 10. SHIPMENT STATUS TESTS
# ==========================================

def test_update_shipment_status(client):
    create_response = client.post(
        "/shipments/",
        json={"reference_number": "SG-TEST-004"}
    )

    shipment_id = create_response.json()["shipment"]["id"]

    response = client.patch(
        f"/shipments/{shipment_id}/status",
        json={"status": "In Transit"}
    )

    assert response.status_code == 200


def test_update_shipment_vehicle(client, test_db):
    with test_db() as db:
        vehicle = Vehicle(
            registration_number="TN02CD5678",
            vehicle_type="Truck",
            owner_name="Test Owner"
        )

        db.add(vehicle)
        db.commit()
        db.refresh(vehicle)

        vehicle_id = vehicle.id

    shipment_response = client.post(
        "/shipments/",
        json={"reference_number": "SG-TEST-005"}
    )

    shipment_id = shipment_response.json()["shipment"]["id"]

    response = client.patch(
        f"/shipments/{shipment_id}/vehicle/{vehicle_id}"
    )

    assert response.status_code == 200


# ==========================================
# 11. LOADING AND UNLOADING TESTS
# ==========================================

def test_update_loading_status(client):
    create_response = client.post(
        "/shipments/",
        json={"reference_number": "SG-TEST-006"}
    )

    shipment_id = create_response.json()["shipment"]["id"]

    response = client.patch(
        f"/shipments/{shipment_id}/loading",
        json={"status": "Completed"}
    )

    assert response.status_code == 200


def test_update_unloading_status(client):
    create_response = client.post(
        "/shipments/",
        json={"reference_number": "SG-TEST-007"}
    )

    shipment_id = create_response.json()["shipment"]["id"]

    response = client.patch(
        f"/shipments/{shipment_id}/unloading",
        json={"status": "Completed"}
    )

    assert response.status_code == 200


def test_loading_timestamp_saved(client, test_db):
    create_response = client.post(
        "/shipments/",
        json={"reference_number": "SG-TEST-008"}
    )

    shipment_id = create_response.json()["shipment"]["id"]

    response = client.patch(
        f"/shipments/{shipment_id}/loading",
        json={"status": "Completed"}
    )

    assert response.status_code == 200

    with test_db() as db:
        shipment = db.get(Shipment, shipment_id)

        assert shipment.loading_status == "Completed"
        assert shipment.loaded_at is not None


def test_unloading_timestamp_saved(client, test_db):
    create_response = client.post(
        "/shipments/",
        json={"reference_number": "SG-TEST-009"}
    )

    shipment_id = create_response.json()["shipment"]["id"]

    response = client.patch(
        f"/shipments/{shipment_id}/unloading",
        json={"status": "Completed"}
    )

    assert response.status_code == 200

    with test_db() as db:
        shipment = db.get(Shipment, shipment_id)

        assert shipment.unloading_status == "Completed"
        assert shipment.unloaded_at is not None


# ==========================================
# 12. DOCK DOOR TESTS
# ==========================================

def test_register_dock(client):
    response = client.post(
        "/shipments/docks",
        json={"dock_number": "DOCK-TEST-01"}
    )

    assert response.status_code == 200
    assert response.json()["dock_number"] == "DOCK-TEST-01"


def test_get_all_docks(client):
    client.post(
        "/shipments/docks",
        json={"dock_number": "DOCK-TEST-02"}
    )

    response = client.get("/shipments/docks")

    assert response.status_code == 200
    assert response.json()["total_docks"] == 1
    assert len(response.json()["docks"]) == 1


def test_assign_and_release_dock(client):
    shipment_response = client.post(
        "/shipments/",
        json={"reference_number": "SG-TEST-010"}
    )

    shipment_id = shipment_response.json()["shipment"]["id"]

    dock_response = client.post(
        "/shipments/docks",
        json={"dock_number": "DOCK-TEST-03"}
    )

    dock_id = dock_response.json()["dock_id"]

    assign_response = client.post(
        f"/shipments/{shipment_id}/assign-dock/{dock_id}"
    )

    assert assign_response.status_code == 200

    release_response = client.post(
        f"/shipments/{shipment_id}/release-dock"
    )

    assert release_response.status_code == 200


def test_dock_cannot_be_assigned_to_two_shipments(client):
    shipment1_response = client.post(
        "/shipments/",
        json={"reference_number": "SG-DOCK-001"}
    )

    shipment2_response = client.post(
        "/shipments/",
        json={"reference_number": "SG-DOCK-002"}
    )

    shipment1_id = shipment1_response.json()["shipment"]["id"]
    shipment2_id = shipment2_response.json()["shipment"]["id"]

    dock_response = client.post(
        "/shipments/docks",
        json={"dock_number": "DOCK-TEST-04"}
    )

    dock_id = dock_response.json()["dock_id"]

    first_assignment = client.post(
        f"/shipments/{shipment1_id}/assign-dock/{dock_id}"
    )

    second_assignment = client.post(
        f"/shipments/{shipment2_id}/assign-dock/{dock_id}"
    )

    assert first_assignment.status_code == 200
    assert second_assignment.status_code == 400


# ==========================================
# 13. HEALTH CHECK
# ==========================================

def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["database"] == "connected"
