
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from src.backend.database import get_db
from src.backend.models import YardSlot, Vehicle


router = APIRouter(
    prefix="/yard",
    tags=["Yard Management"]
)


# ==========================================
# REQUEST SCHEMAS
# ==========================================

class YardSlotCreate(BaseModel):
    slot_number: str
    zone: str | None = None


class YardAssignment(BaseModel):
    slot_number: str
    vehicle_id: int


# ==========================================
# 1. REGISTER PARKING SLOT
# ==========================================

@router.post("/slots")
def create_yard_slot(
    slot: YardSlotCreate,
    db: Session = Depends(get_db)
):

    existing_slot = db.query(YardSlot).filter(
        YardSlot.slot_number == slot.slot_number
    ).first()

    if existing_slot:
        raise HTTPException(
            status_code=400,
            detail="Parking slot already exists"
        )

    new_slot = YardSlot(
        slot_number=slot.slot_number,
        zone=slot.zone,
        status="Available"
    )

    db.add(new_slot)
    db.commit()
    db.refresh(new_slot)

    return {
        "message": "Parking slot registered successfully",
        "slot_id": new_slot.id,
        "slot_number": new_slot.slot_number,
        "zone": new_slot.zone,
        "status": new_slot.status
    }


# ==========================================
# 2. GET ALL PARKING SLOTS
# ==========================================

@router.get("/slots")
def get_all_slots(
    db: Session = Depends(get_db)
):

    slots = db.query(YardSlot).order_by(
        YardSlot.slot_number
    ).all()

    return slots


# ==========================================
# 3. GET AVAILABLE PARKING SLOTS
# ==========================================

@router.get("/slots/available")
def get_available_slots(
    db: Session = Depends(get_db)
):

    slots = db.query(YardSlot).filter(
        YardSlot.status == "Available",
        YardSlot.assigned_vehicle_id.is_(None)
    ).order_by(
        YardSlot.slot_number
    ).all()

    return {
        "total_available": len(slots),
        "slots": slots
    }


# ==========================================
# 4. ASSIGN PARKING SLOT TO VEHICLE
# ==========================================

@router.post("/assign")
def assign_parking_slot(
    assignment: YardAssignment,
    db: Session = Depends(get_db)
):

    # Find parking slot
    slot = db.query(YardSlot).filter(
        YardSlot.slot_number == assignment.slot_number
    ).with_for_update().first()

    if not slot:
        raise HTTPException(
            status_code=404,
            detail="Parking slot not found"
        )

    # Check slot availability
    if slot.status != "Available" or slot.assigned_vehicle_id is not None:
        raise HTTPException(
            status_code=400,
            detail="Parking slot is already occupied"
        )

    # Find vehicle
    vehicle = db.query(Vehicle).filter(
        Vehicle.id == assignment.vehicle_id
    ).first()

    if not vehicle:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    # Check whether vehicle already has a slot
    existing_assignment = db.query(YardSlot).filter(
        YardSlot.assigned_vehicle_id == assignment.vehicle_id
    ).first()

    if existing_assignment:
        raise HTTPException(
            status_code=400,
            detail=f"Vehicle is already assigned to slot {existing_assignment.slot_number}"
        )

    # Assign vehicle
    slot.assigned_vehicle_id = vehicle.id
    slot.status = "Occupied"
    slot.assigned_at = datetime.now(timezone.utc)

    try:
        db.commit()
        db.refresh(slot)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Assignment conflict. Check slot and vehicle availability."
        )

    return {
        "message": "Parking slot assigned successfully",
        "slot_number": slot.slot_number,
        "vehicle_id": vehicle.id,
        "registration_number": vehicle.registration_number,
        "status": slot.status,
        "assigned_at": slot.assigned_at
    }


# ==========================================
# 5. RELEASE PARKING SLOT
# ==========================================

@router.post("/release/{slot_number}")
def release_parking_slot(
    slot_number: str,
    db: Session = Depends(get_db)
):

    slot = db.query(YardSlot).filter(
        YardSlot.slot_number == slot_number
    ).first()

    if not slot:
        raise HTTPException(
            status_code=404,
            detail="Parking slot not found"
        )

    if slot.status == "Available" or slot.assigned_vehicle_id is None:
        raise HTTPException(
            status_code=400,
            detail="Parking slot is already available"
        )

    released_vehicle_id = slot.assigned_vehicle_id

    slot.assigned_vehicle_id = None
    slot.status = "Available"
    slot.assigned_at = None

    db.commit()
    db.refresh(slot)

    return {
        "message": "Parking slot released successfully",
        "slot_number": slot.slot_number,
        "released_vehicle_id": released_vehicle_id,
        "status": slot.status
    }
