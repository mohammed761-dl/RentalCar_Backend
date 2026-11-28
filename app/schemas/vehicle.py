from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import VehicleStatus


class VehicleCreate(BaseModel):
    registration_plate: str = Field(min_length=1, max_length=50)
    brand: str = Field(min_length=1, max_length=100)
    model: str | None = Field(default=None, max_length=100)
    year: int | None = Field(default=None, ge=1886, le=2100)
    color: str | None = Field(default=None, max_length=50)
    vin: str | None = Field(default=None, min_length=17, max_length=17)
    current_mileage: int = Field(default=0, ge=0)
    daily_price: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    status: VehicleStatus = VehicleStatus.AVAILABLE


class VehicleUpdate(BaseModel):
    registration_plate: str | None = Field(default=None, min_length=1, max_length=50)
    brand: str | None = Field(default=None, min_length=1, max_length=100)
    model: str | None = Field(default=None, max_length=100)
    year: int | None = Field(default=None, ge=1886, le=2100)
    color: str | None = Field(default=None, max_length=50)
    vin: str | None = Field(default=None, min_length=17, max_length=17)
    current_mileage: int | None = Field(default=None, ge=0)
    daily_price: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    status: VehicleStatus | None = None


class VehicleRead(VehicleCreate):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company_id: UUID
    created_at: datetime
    updated_at: datetime
