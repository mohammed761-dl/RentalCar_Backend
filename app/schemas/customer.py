from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CustomerCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=200)
    birth_date: date | None = None
    nationality: str | None = Field(default=None, max_length=100)
    address: str | None = Field(default=None, max_length=500)
    phone: str | None = Field(default=None, max_length=30)
    driving_licence_number: str | None = Field(default=None, max_length=100)
    driving_licence_issued_at: date | None = None
    licence_expiry_date: date | None = None
    passport_number: str | None = Field(default=None, max_length=100)
    passport_issued_at: date | None = None
    national_id_number: str | None = Field(default=None, max_length=100)
    national_id_issued_at: date | None = None


class CustomerUpdate(CustomerCreate):
    full_name: str | None = Field(default=None, min_length=2, max_length=200)


class CustomerRead(CustomerCreate):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company_id: UUID
    created_at: datetime
    updated_at: datetime
