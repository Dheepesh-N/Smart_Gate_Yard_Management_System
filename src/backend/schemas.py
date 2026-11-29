
from datetime import datetime
from zoneinfo import ZoneInfo
from pydantic import BaseModel, ConfigDict, Field, field_serializer


class VehicleCreate(BaseModel):
    registration_number: str = Field(
        ...,
        min_length=5,
        max_length=20,
        examples=["TN01AB1234"]
    )
    vehicle_type: str | None = Field(default=None, max_length=50)
    owner_name: str | None = Field(default=None, max_length=100)


class VehicleUpdate(BaseModel):
    registration_number: str | None = Field(
        default=None,
        min_length=5,
        max_length=20
    )
    vehicle_type: str | None = Field(default=None, max_length=50)
    owner_name: str | None = Field(default=None, max_length=100)


class VehicleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    registration_number: str
    vehicle_type: str | None
    owner_name: str | None


IST = ZoneInfo("Asia/Kolkata")


class GateEntryRequest(BaseModel):
    registration_number: str = Field(
        ...,
        min_length=5,
        max_length=20,
        examples=["TN01AB1234"]
    )
    driver_id: int | None = None
    shipment_id: int | None = None


class GateExitRequest(BaseModel):
    registration_number: str = Field(
        ...,
        min_length=5,
        max_length=20
    )


class GateRecordResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    vehicle_id: int
    driver_id: int | None
    shipment_id: int | None
    entry_time: datetime
    exit_time: datetime | None
    status: str

    @field_serializer("entry_time", "exit_time")
    def convert_to_ist(self, value: datetime | None) -> str | None:
        if value is None:
            return None

        # SQLite may return a naive datetime.
        # Our application stores these values as UTC.
        if value.tzinfo is None:
            value = value.replace(tzinfo=ZoneInfo("UTC"))

        return value.astimezone(IST).isoformat()


