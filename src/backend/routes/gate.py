
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from src.backend.database import get_db
from src.backend.models import Vehicle, Driver, Shipment, GateRecord
from src.backend.schemas import (
    GateEntryRequest,
    GateExitRequest,
    GateRecordResponse
)

router = APIRouter(
    prefix="/gate",
    tags=["Gate Management"]
)


def utc_now():
    """Return the current timezone-aware UTC time."""
    return datetime.now(timezone.utc)


def find_vehicle(db: Session, registration_number: str):
    """Find a vehicle using a normalized registration number."""
    registration_number = registration_number.strip().upper()

    return db.scalar(
        select(Vehicle).where(
            func.upper(Vehicle.registration_number) == registration_number
        )
    )


def find_active_record(db: Session, vehicle_id: int):
    """Find an entry that has not yet been exited."""
    return db.scalar(
        select(GateRecord).where(
            GateRecord.vehicle_id == vehicle_id,
            GateRecord.status == "Inside",
            GateRecord.exit_time.is_(None)
        )
    )


@router.post("/entry", response_model=GateRecordResponse)
def truck_entry(
    entry_data: GateEntryRequest,
    db: Session = Depends(get_db)
):
    vehicle = find_vehicle(db, entry_data.registration_number)

    if vehicle is None:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not registered"
        )

    # Prevent duplicate active entries.
    active_record = find_active_record(db, vehicle.id)

    if active_record:
        raise HTTPException(
            status_code=409,
            detail="Vehicle is already inside the yard"
        )

    # Validate optional driver.
    if entry_data.driver_id is not None:
        driver = db.get(Driver, entry_data.driver_id)

        if driver is None:
            raise HTTPException(
                status_code=404,
                detail="Driver not found"
            )

    # Validate optional shipment.
    if entry_data.shipment_id is not None:
        shipment = db.get(Shipment, entry_data.shipment_id)

        if shipment is None:
            raise HTTPException(
                status_code=404,
                detail="Shipment not found"
            )

        if shipment.vehicle_id != vehicle.id:
            raise HTTPException(
                status_code=400,
                detail="Shipment does not belong to this vehicle"
            )

        if (
            entry_data.driver_id is not None
            and shipment.driver_id != entry_data.driver_id
        ):
            raise HTTPException(
                status_code=400,
                detail="Shipment does not belong to this driver"
            )

    # Always store UTC, never IST.
    new_record = GateRecord(
        vehicle_id=vehicle.id,
        driver_id=entry_data.driver_id,
        shipment_id=entry_data.shipment_id,
        entry_time=utc_now(),
        exit_time=None,
        status="Inside"
    )

    try:
        db.add(new_record)
        db.commit()
        db.refresh(new_record)
        return new_record

    except Exception:
        db.rollback()
        raise


@router.post("/exit", response_model=GateRecordResponse)
def truck_exit(
    exit_data: GateExitRequest,
    db: Session = Depends(get_db)
):
    vehicle = find_vehicle(db, exit_data.registration_number)

    if vehicle is None:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not registered"
        )

    active_record = find_active_record(db, vehicle.id)

    if active_record is None:
        raise HTTPException(
            status_code=404,
            detail="No active gate entry found for this vehicle"
        )

    # Always store UTC, never IST.
    active_record.exit_time = utc_now()
    active_record.status = "Exited"

    try:
        db.commit()
        db.refresh(active_record)
        return active_record

    except Exception:
        db.rollback()
        raise


@router.get("/active", response_model=list[GateRecordResponse])
def get_active_vehicles(db: Session = Depends(get_db)):
    return db.scalars(
        select(GateRecord)
        .where(
            GateRecord.status == "Inside",
            GateRecord.exit_time.is_(None)
        )
        .order_by(GateRecord.entry_time.desc())
    ).all()


@router.get("/history", response_model=list[GateRecordResponse])
def get_gate_history(db: Session = Depends(get_db)):
    return db.scalars(
        select(GateRecord)
        .order_by(GateRecord.entry_time.desc())
    ).all()
