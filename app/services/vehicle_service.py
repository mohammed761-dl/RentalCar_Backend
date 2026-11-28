from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.vehicle import Vehicle
from app.schemas.vehicle import VehicleCreate, VehicleUpdate


def list_vehicles(db: Session, company_id: UUID) -> list[Vehicle]:
    return list(db.scalars(select(Vehicle).where(Vehicle.company_id == company_id).order_by(Vehicle.created_at.desc())))


def get_vehicle(db: Session, company_id: UUID, vehicle_id: UUID) -> Vehicle | None:
    return db.scalar(select(Vehicle).where(Vehicle.company_id == company_id, Vehicle.id == vehicle_id))


def create_vehicle(db: Session, company_id: UUID, payload: VehicleCreate) -> Vehicle:
    vehicle = Vehicle(company_id=company_id, **payload.model_dump())
    db.add(vehicle); db.commit(); db.refresh(vehicle)
    return vehicle


def update_vehicle(db: Session, vehicle: Vehicle, payload: VehicleUpdate) -> Vehicle:
    for field, value in payload.model_dump(exclude_unset=True).items(): setattr(vehicle, field, value)
    db.commit(); db.refresh(vehicle)
    return vehicle
