from pydantic import BaseModel, ConfigDict, Field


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