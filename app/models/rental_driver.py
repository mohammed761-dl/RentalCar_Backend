from __future__ import annotations

from uuid import UUID, uuid4

from sqlalchemy import Enum, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import DriverType, enum_values


class RentalDriver(Base):
    __tablename__ = "rental_drivers"
    __table_args__ = (UniqueConstraint("rental_id", "customer_id", name="uq_rental_driver_customer"),)

    id: Mapped[UUID] = mapped_column(PostgreSQLUUID(as_uuid=True), primary_key=True, default=uuid4)
    rental_id: Mapped[UUID] = mapped_column(PostgreSQLUUID(as_uuid=True), ForeignKey("rentals.id"), nullable=False, index=True)
    customer_id: Mapped[UUID] = mapped_column(PostgreSQLUUID(as_uuid=True), ForeignKey("customers.id"), nullable=False, index=True)
    driver_type: Mapped[DriverType] = mapped_column(Enum(DriverType, name="driver_type", values_callable=enum_values), nullable=False)

    rental: Mapped["Rental"] = relationship(back_populates="drivers")
    customer: Mapped["Customer"] = relationship(back_populates="rental_drivers")
