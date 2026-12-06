
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey
)

from sqlalchemy.orm import relationship

from src.backend.database import Base


# ==========================================
# 1. VEHICLES TABLE
# ==========================================

class Vehicle(Base):

    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)

    registration_number = Column(
        String(20),
        unique=True,
        nullable=False,
        index=True
    )

    vehicle_type = Column(String(50))
    owner_name = Column(String(100))

    # Relationships
    shipments = relationship(
        "Shipment",
        back_populates="vehicle"
    )

    gate_records = relationship(
        "GateRecord",
        back_populates="vehicle"
    )

    yard_slot = relationship(
        "YardSlot",
        back_populates="vehicle",
        uselist=False
    )


# ==========================================
# 2. DRIVERS TABLE
# ==========================================

class Driver(Base):

    __tablename__ = "drivers"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), nullable=False)

    license_number = Column(
        String(50),
        unique=True,
        nullable=False
    )

    phone = Column(String(15))

    # Relationships
    shipments = relationship(
        "Shipment",
        back_populates="driver"
    )

    gate_records = relationship(
        "GateRecord",
        back_populates="driver"
    )


# ==========================================
# 3. SHIPMENTS TABLE
# ==========================================

class Shipment(Base):

    __tablename__ = "shipments"

    id = Column(Integer, primary_key=True, index=True)

    reference_number = Column(
        String(50),
        unique=True,
        nullable=False
    )

    vehicle_id = Column(
        Integer,
        ForeignKey("vehicles.id")
    )

    driver_id = Column(
        Integer,
        ForeignKey("drivers.id")
    )

    origin = Column(String(100))
    destination = Column(String(100))

    status = Column(
        String(30),
        default="Pending"
    )

    # Loading and unloading tracking
    loading_status = Column(
        String(30),
        default="Pending",
        nullable=False
    )

    unloading_status = Column(
        String(30),
        default="Pending",
        nullable=False
    )

    loaded_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    unloaded_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    # Relationships
    vehicle = relationship(
        "Vehicle",
        back_populates="shipments"
    )

    driver = relationship(
        "Driver",
        back_populates="shipments"
    )

    gate_records = relationship(
        "GateRecord",
        back_populates="shipment"
    )

    dock_assignment = relationship(
        "DockDoor",
        back_populates="shipment",
        uselist=False
    )


# ==========================================
# 4. GATE RECORDS TABLE
# ==========================================

class GateRecord(Base):

    __tablename__ = "gate_records"

    id = Column(Integer, primary_key=True, index=True)

    vehicle_id = Column(
        Integer,
        ForeignKey("vehicles.id"),
        nullable=False
    )

    driver_id = Column(
        Integer,
        ForeignKey("drivers.id"),
        nullable=True
    )

    shipment_id = Column(
        Integer,
        ForeignKey("shipments.id"),
        nullable=True
    )

    entry_time = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    exit_time = Column(
        DateTime(timezone=True),
        nullable=True
    )

    status = Column(
        String(30),
        default="Inside"
    )

    # Relationships
    vehicle = relationship(
        "Vehicle",
        back_populates="gate_records"
    )

    driver = relationship(
        "Driver",
        back_populates="gate_records"
    )

    shipment = relationship(
        "Shipment",
        back_populates="gate_records"
    )


# ==========================================
# 5. YARD SLOTS TABLE
# ==========================================

class YardSlot(Base):

    __tablename__ = "yard_slots"

    id = Column(Integer, primary_key=True, index=True)

    slot_number = Column(
        String(20),
        unique=True,
        nullable=False,
        index=True
    )

    zone = Column(String(50), nullable=True)

    status = Column(
        String(20),
        default="Available",
        nullable=False
    )

    assigned_vehicle_id = Column(
        Integer,
        ForeignKey("vehicles.id"),
        unique=True,
        nullable=True
    )

    assigned_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    # Relationship
    vehicle = relationship(
        "Vehicle",
        back_populates="yard_slot"
    )


# ==========================================
# 6. DOCK DOORS TABLE
# ==========================================

class DockDoor(Base):

    __tablename__ = "dock_doors"

    id = Column(Integer, primary_key=True, index=True)

    dock_number = Column(
        String(20),
        unique=True,
        nullable=False,
        index=True
    )

    status = Column(
        String(20),
        default="Available",
        nullable=False
    )

    assigned_shipment_id = Column(
        Integer,
        ForeignKey("shipments.id"),
        unique=True,
        nullable=True
    )

    assigned_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    # Relationship
    shipment = relationship(
        "Shipment",
        back_populates="dock_assignment"
    )
