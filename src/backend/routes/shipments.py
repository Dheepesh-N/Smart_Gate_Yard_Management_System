
from datetime import datetime, timezone
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from src.backend.database import get_db
from src.backend.models import (
    Shipment,
    Vehicle,
    Driver,
    DockDoor
)


router = APIRouter(
    prefix="/shipments",
    tags=["Shipment Management"]
)


# ==========================================
# REQUEST SCHEMAS
# ==========================================

class ShipmentCreate(BaseModel):

    reference_number: str
    vehicle_id: Optional[int] = None
    driver_id: Optional[int] = None
    origin: Optional[str] = None
    destination: Optional[str] = None


class ShipmentStatusUpdate(BaseModel):

    status: Literal[
        "Pending",
        "In Transit",
        "Completed",
        "Cancelled"
    ]


class LoadingUpdate(BaseModel):

    status: Literal[
        "Pending",
        "In Progress",
        "Completed"
    ]


class UnloadingUpdate(BaseModel):

    status: Literal[
        "Pending",
        "In Progress",
        "Completed"
    ]


class DockCreate(BaseModel):

    dock_number: str


# ==========================================
# 1. REGISTER SHIPMENT
# ==========================================

@router.post("/")
def register_shipment(
    data: ShipmentCreate,
    db: Session = Depends(get_db)
):

    existing = db.query(Shipment).filter(
        Shipment.reference_number == data.reference_number
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Shipment reference already exists"
        )

    if data.vehicle_id is not None:

        vehicle = db.query(Vehicle).filter(
            Vehicle.id == data.vehicle_id
        ).first()

        if not vehicle:
            raise HTTPException(
                status_code=404,
                detail="Vehicle not found"
            )

    if data.driver_id is not None:

        driver = db.query(Driver).filter(
            Driver.id == data.driver_id
        ).first()

        if not driver:
            raise HTTPException(
                status_code=404,
                detail="Driver not found"
            )

    shipment = Shipment(
        reference_number=data.reference_number,
        vehicle_id=data.vehicle_id,
        driver_id=data.driver_id,
        origin=data.origin,
        destination=data.destination,
        status="Pending",
        loading_status="Pending",
        unloading_status="Pending"
    )

    db.add(shipment)

    try:
        db.commit()
        db.refresh(shipment)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Shipment registration conflict"
        )

    return {
        "message": "Shipment registered successfully",
        "shipment": shipment
    }


# ==========================================
# 2. GET ALL SHIPMENTS
# ==========================================

@router.get("/")
def get_all_shipments(
    db: Session = Depends(get_db)
):

    shipments = db.query(Shipment).order_by(
        Shipment.id.desc()
    ).all()

    return {
        "total_shipments": len(shipments),
        "shipments": shipments
    }


# ==========================================
# 3. REGISTER DOCK DOOR
# ==========================================

@router.post("/docks")
def register_dock(
    data: DockCreate,
    db: Session = Depends(get_db)
):

    existing = db.query(DockDoor).filter(
        DockDoor.dock_number == data.dock_number
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Dock door already exists"
        )

    dock = DockDoor(
        dock_number=data.dock_number,
        status="Available"
    )

    db.add(dock)

    try:
        db.commit()
        db.refresh(dock)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Dock registration conflict"
        )

    return {
        "message": "Dock door registered successfully",
        "dock_id": dock.id,
        "dock_number": dock.dock_number,
        "status": dock.status
    }


# ==========================================
# 4. GET ALL DOCK DOORS
# IMPORTANT:
# Keep this BEFORE /{shipment_id}
# ==========================================

@router.get("/docks")
def get_all_docks(
    db: Session = Depends(get_db)
):

    docks = db.query(DockDoor).order_by(
        DockDoor.dock_number
    ).all()

    return {
        "total_docks": len(docks),
        "docks": docks
    }


# ==========================================
# 5. GET SHIPMENT BY ID
# ==========================================

@router.get("/{shipment_id}")
def get_shipment(
    shipment_id: int,
    db: Session = Depends(get_db)
):

    shipment = db.query(Shipment).filter(
        Shipment.id == shipment_id
    ).first()

    if not shipment:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found"
        )

    return shipment


# ==========================================
# 6. UPDATE SHIPMENT STATUS
# ==========================================

@router.patch("/{shipment_id}/status")
def update_shipment_status(
    shipment_id: int,
    data: ShipmentStatusUpdate,
    db: Session = Depends(get_db)
):

    shipment = db.query(Shipment).filter(
        Shipment.id == shipment_id
    ).first()

    if not shipment:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found"
        )

    shipment.status = data.status

    db.commit()
    db.refresh(shipment)

    return {
        "message": "Shipment status updated",
        "shipment_id": shipment.id,
        "status": shipment.status
    }


# ==========================================
# 7. ASSOCIATE VEHICLE WITH SHIPMENT
# ==========================================

@router.patch("/{shipment_id}/vehicle/{vehicle_id}")
def associate_vehicle(
    shipment_id: int,
    vehicle_id: int,
    db: Session = Depends(get_db)
):

    shipment = db.query(Shipment).filter(
        Shipment.id == shipment_id
    ).first()

    if not shipment:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found"
        )

    vehicle = db.query(Vehicle).filter(
        Vehicle.id == vehicle_id
    ).first()

    if not vehicle:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    shipment.vehicle_id = vehicle.id

    db.commit()
    db.refresh(shipment)

    return {
        "message": "Vehicle associated with shipment",
        "shipment_id": shipment.id,
        "vehicle_id": vehicle.id,
        "registration_number": vehicle.registration_number
    }


# ==========================================
# 8. TRACK LOADING
# ==========================================

@router.patch("/{shipment_id}/loading")
def update_loading_status(
    shipment_id: int,
    data: LoadingUpdate,
    db: Session = Depends(get_db)
):

    shipment = db.query(Shipment).filter(
        Shipment.id == shipment_id
    ).first()

    if not shipment:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found"
        )

    shipment.loading_status = data.status

    if data.status == "Completed":

        shipment.loaded_at = datetime.now(timezone.utc)

    else:

        shipment.loaded_at = None

    db.commit()
    db.refresh(shipment)

    return {
        "message": "Loading status updated",
        "shipment_id": shipment.id,
        "loading_status": shipment.loading_status,
        "loaded_at": shipment.loaded_at
    }


# ==========================================
# 9. TRACK UNLOADING
# ==========================================

@router.patch("/{shipment_id}/unloading")
def update_unloading_status(
    shipment_id: int,
    data: UnloadingUpdate,
    db: Session = Depends(get_db)
):

    shipment = db.query(Shipment).filter(
        Shipment.id == shipment_id
    ).first()

    if not shipment:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found"
        )

    shipment.unloading_status = data.status

    if data.status == "Completed":

        shipment.unloaded_at = datetime.now(timezone.utc)

    else:

        shipment.unloaded_at = None

    db.commit()
    db.refresh(shipment)

    return {
        "message": "Unloading status updated",
        "shipment_id": shipment.id,
        "unloading_status": shipment.unloading_status,
        "unloaded_at": shipment.unloaded_at
    }


# ==========================================
# 10. ASSIGN DOCK TO SHIPMENT
# ==========================================

@router.post("/{shipment_id}/assign-dock/{dock_id}")
def assign_dock(
    shipment_id: int,
    dock_id: int,
    db: Session = Depends(get_db)
):

    shipment = db.query(Shipment).filter(
        Shipment.id == shipment_id
    ).first()

    if not shipment:
        raise HTTPException(
            status_code=404,
            detail="Shipment not found"
        )

    dock = db.query(DockDoor).filter(
        DockDoor.id == dock_id
    ).first()

    if not dock:
        raise HTTPException(
            status_code=404,
            detail="Dock door not found"
        )

    if (
        dock.status != "Available"
        or dock.assigned_shipment_id is not None
    ):

        raise HTTPException(
            status_code=400,
            detail="Dock door is already occupied"
        )

    existing_assignment = db.query(DockDoor).filter(
        DockDoor.assigned_shipment_id == shipment_id
    ).first()

    if existing_assignment:

        raise HTTPException(
            status_code=400,
            detail=(
                "Shipment already assigned to dock "
                f"{existing_assignment.dock_number}"
            )
        )

    dock.assigned_shipment_id = shipment.id
    dock.status = "Occupied"
    dock.assigned_at = datetime.now(timezone.utc)

    try:
        db.commit()
        db.refresh(dock)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Dock assignment conflict"
        )

    return {
        "message": "Dock assigned successfully",
        "shipment_id": shipment.id,
        "dock_number": dock.dock_number,
        "dock_status": dock.status
    }


# ==========================================
# 11. RELEASE DOCK
# ==========================================

@router.post("/{shipment_id}/release-dock")
def release_dock(
    shipment_id: int,
    db: Session = Depends(get_db)
):

    dock = db.query(DockDoor).filter(
        DockDoor.assigned_shipment_id == shipment_id
    ).first()

    if not dock:
        raise HTTPException(
            status_code=404,
            detail="No dock is assigned to this shipment"
        )

    dock.assigned_shipment_id = None
    dock.status = "Available"
    dock.assigned_at = None

    db.commit()
    db.refresh(dock)

    return {
        "message": "Dock released successfully",
        "dock_number": dock.dock_number,
        "status": dock.status
    }
