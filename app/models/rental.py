from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import Boolean, CheckConstraint, DateTime, Enum, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import RentalStatus, enum_values


class Rental(Base):
    __tablename__ = "rentals"
    __table_args__ = (
        UniqueConstraint("company_id", "contract_number", name="uq_rental_company_contract"),
        CheckConstraint("expected_return_at > departure_at", name="ck_rental_expected_return_after_departure"),
        CheckConstraint("actual_return_at IS NULL OR actual_return_at >= departure_at", name="ck_rental_actual_return_after_departure"),
    )

    id: Mapped[UUID] = mapped_column(PostgreSQLUUID(as_uuid=True), primary_key=True, default=uuid4)
    company_id: Mapped[UUID] = mapped_column(PostgreSQLUUID(as_uuid=True), ForeignKey("companies.id"), nullable=False, index=True)
    vehicle_id: Mapped[UUID] = mapped_column(PostgreSQLUUID(as_uuid=True), ForeignKey("vehicles.id"), nullable=False, index=True)
    primary_customer_id: Mapped[UUID] = mapped_column(PostgreSQLUUID(as_uuid=True), ForeignKey("customers.id"), nullable=False, index=True)
    contract_number: Mapped[str] = mapped_column(String(100), nullable=False)
    departure_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    expected_return_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    actual_return_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    delivery_location: Mapped[str | None] = mapped_column(String(250), nullable=True)
    return_location: Mapped[str | None] = mapped_column(String(250), nullable=True)
    insurance_type: Mapped[str | None] = mapped_column(String(150), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    pickup_mileage: Mapped[int | None] = mapped_column(Integer, nullable=True)
    return_mileage: Mapped[int | None] = mapped_column(Integer, nullable=True)
    pickup_fuel_level: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    return_fuel_level: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    pickup_condition_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    return_condition_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    daily_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    extra_fees: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0, server_default="0")
    total_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    advance_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0, server_default="0")
    remaining_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    has_radio: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")
    has_gps: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")
    has_baby_seat: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")
    has_air_conditioning: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")
    status: Mapped[RentalStatus] = mapped_column(Enum(RentalStatus, name="rental_status", values_callable=enum_values), nullable=False, default=RentalStatus.DRAFT, server_default=RentalStatus.DRAFT.value)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    company: Mapped["Company"] = relationship(back_populates="rentals")
    vehicle: Mapped["Vehicle"] = relationship(back_populates="rentals")
    primary_customer: Mapped["Customer"] = relationship(back_populates="primary_rentals")
    drivers: Mapped[list["RentalDriver"]] = relationship(back_populates="rental", cascade="all, delete-orphan")
    payments: Mapped[list["Payment"]] = relationship(back_populates="rental", cascade="all, delete-orphan")
