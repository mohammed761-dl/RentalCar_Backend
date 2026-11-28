from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import PaymentMethod, PaymentStatus, PaymentType


class PaymentCreate(BaseModel):
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    payment_type: PaymentType
    payment_method: PaymentMethod
    payment_date: datetime | None = None
    status: PaymentStatus = PaymentStatus.COMPLETED
    reference: str | None = Field(default=None, max_length=150)


class PaymentRead(PaymentCreate):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    rental_id: UUID
    created_at: datetime


class PaymentUpdate(BaseModel):
    status: PaymentStatus | None = None
    reference: str | None = Field(default=None, max_length=150)
