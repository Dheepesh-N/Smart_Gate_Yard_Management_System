from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.backend.database import get_db
from src.backend.models import Vehicle, Shipment, GateRecord
from src.backend.schemas import (
    VehicleCreate,
    VehicleUpdate,
    VehicleResponse
)

router = APIRouter(
    prefix="/vehicles",
    tags=["Vehicles"]
)


# 1. Register a new vehicle
@router.post(
    "/",
    response_model=VehicleResponse,
    status_code=status.HTTP_201_CREATED
)
def create_vehicle(
    vehicle_data: VehicleCreate,
    db: Session = Depends(get_db)
):
    existing_vehicle = db.scalar(
        select(Vehicle).where(
            Vehicle.registration_number
            == vehicle_data.registration_number
        )
    )

    if existing_vehicle:
        raise HTTPException(
            status_code=409,
            detail="Vehicle registration number already exists"
        )

    new_vehicle = Vehicle(**vehicle_data.model_dump())

    db.add(new_vehicle)

    try:
        db.commit()
        db.refresh(new_vehicle)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Vehicle registration number already exists"
        )

    return new_vehicle


# 2. Retrieve all vehicles
@router.get("/", response_model=list[VehicleResponse])
def get_all_vehicles(db: Session = Depends(get_db)):
    vehicles = db.scalars(
        select(Vehicle).order_by(Vehicle.id)
    ).all()

    return vehicles


# 3. Retrieve a vehicle by ID
@router.get("/{vehicle_id}", response_model=VehicleResponse)
def get_vehicle(
    vehicle_id: int,
    db: Session = Depends(get_db)
):
    vehicle = db.get(Vehicle, vehicle_id)

    if vehicle is None:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    return vehicle


# 4. Update vehicle details
@router.put("/{vehicle_id}", response_model=VehicleResponse)
def update_vehicle(
    vehicle_id: int,
    vehicle_data: VehicleUpdate,
    db: Session = Depends(get_db)
):
    vehicle = db.get(Vehicle, vehicle_id)

    if vehicle is None:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    update_data = vehicle_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No fields provided for update"
        )

    if (
        "registration_number" in update_data
        and update_data["registration_number"]
        != vehicle.registration_number
    ):
        duplicate = db.scalar(
            select(Vehicle).where(
                Vehicle.registration_number
                == update_data["registration_number"]
            )
        )

        if duplicate:
            raise HTTPException(
                status_code=409,
                detail="Vehicle registration number already exists"
            )

    for field, value in update_data.items():
        setattr(vehicle, field, value)

    try:
        db.commit()
        db.refresh(vehicle)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Vehicle update conflicts with existing data"
        )

    return vehicle


# 5. Delete a vehicle
@router.delete("/{vehicle_id}")
def delete_vehicle(
    vehicle_id: int,
    db: Session = Depends(get_db)
):
    vehicle = db.get(Vehicle, vehicle_id)

    if vehicle is None:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    # Preserve vehicles linked to shipment or gate history.
    has_shipments = db.scalar(
        select(Shipment.id)
        .where(Shipment.vehicle_id == vehicle_id)
        .limit(1)
    )

    has_gate_records = db.scalar(
        select(GateRecord.id)
        .where(GateRecord.vehicle_id == vehicle_id)
        .limit(1)
    )

    if has_shipments or has_gate_records:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete vehicle because it has shipment or gate records"
        )

    db.delete(vehicle)
    db.commit()

    return {
        "message": "Vehicle deleted successfully",
        "vehicle_id": vehicle_id
    }
