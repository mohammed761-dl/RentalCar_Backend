from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.enums import DriverType, RentalStatus


class RentalCreate(BaseModel):
    vehicle_id: UUID
    primary_customer_id: UUID
    contract_number: str = Field(min_length=1, max_length=100)
    departure_at: datetime
    expected_return_at: datetime
    delivery_location: str | None = Field(default=None, max_length=250)
    return_location: str | None = Field(default=None, max_length=250)
    insurance_type: str | None = Field(default=None, max_length=150)
    notes: str | None = None
    daily_price: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    extra_fees: Decimal = Field(default=Decimal("0"), ge=0, max_digits=12, decimal_places=2)
    has_radio: bool = False
    has_gps: bool = False
    has_baby_seat: bool = False
    has_air_conditioning: bool = False

    @model_validator(mode="after")
    def return_must_follow_departure(self) -> "RentalCreate":
        if self.expected_return_at <= self.departure_at:
            raise ValueError("expected_return_at must be after departure_at")
        return self


class RentalUpdate(BaseModel):
    expected_return_at: datetime | None = None
    actual_return_at: datetime | None = None
    delivery_location: str | None = Field(default=None, max_length=250)
    return_location: str | None = Field(default=None, max_length=250)
    insurance_type: str | None = Field(default=None, max_length=150)
    notes: str | None = None
    pickup_mileage: int | None = Field(default=None, ge=0)
    return_mileage: int | None = Field(default=None, ge=0)
    pickup_fuel_level: Decimal | None = Field(default=None, ge=0, le=100, max_digits=5, decimal_places=2)
    return_fuel_level: Decimal | None = Field(default=None, ge=0, le=100, max_digits=5, decimal_places=2)
    pickup_condition_notes: str | None = None
    return_condition_notes: str | None = None
    daily_price: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    extra_fees: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=2)
    has_radio: bool | None = None
    has_gps: bool | None = None
    has_baby_seat: bool | None = None
    has_air_conditioning: bool | None = None
    status: RentalStatus | None = None


class RentalRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company_id: UUID
    vehicle_id: UUID
    primary_customer_id: UUID
    contract_number: str
    departure_at: datetime
    expected_return_at: datetime
    actual_return_at: datetime | None
    delivery_location: str | None
    return_location: str | None
    insurance_type: str | None
    notes: str | None
    pickup_mileage: int | None
    return_mileage: int | None
    pickup_fuel_level: Decimal | None
    return_fuel_level: Decimal | None
    pickup_condition_notes: str | None
    return_condition_notes: str | None
    daily_price: Decimal
    extra_fees: Decimal
    total_price: Decimal
    advance_amount: Decimal
    remaining_amount: Decimal
    has_radio: bool
    has_gps: bool
    has_baby_seat: bool
    has_air_conditioning: bool
    status: RentalStatus
    created_at: datetime
    updated_at: datetime


class RentalDriverCreate(BaseModel):
    customer_id: UUID
    driver_type: DriverType = DriverType.SECONDARY


class RentalDriverRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    rental_id: UUID
    customer_id: UUID
    driver_type: DriverType


class RentalPickup(BaseModel):
    pickup_mileage: int = Field(ge=0)
    pickup_fuel_level: Decimal = Field(ge=0, le=100, max_digits=5, decimal_places=2)
    pickup_condition_notes: str | None = None


class RentalReturn(BaseModel):
    actual_return_at: datetime
    return_mileage: int = Field(ge=0)
    return_fuel_level: Decimal = Field(ge=0, le=100, max_digits=5, decimal_places=2)
    return_condition_notes: str | None = None
    extra_fees: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=2)


class RentalExtension(BaseModel):
    expected_return_at: datetime
