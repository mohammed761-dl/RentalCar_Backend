from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.vehicle import VehicleCreate, VehicleRead, VehicleUpdate
from app.services import vehicle_service

router = APIRouter(prefix="/companies/{company_id}/vehicles", tags=["Vehicles"])
DbSession = Annotated[Session, Depends(get_db)]

def found(db: DbSession, company_id: UUID, vehicle_id: UUID):
    item = vehicle_service.get_vehicle(db, company_id, vehicle_id)
    if not item: raise HTTPException(404, "Vehicle not found")
    return item

@router.get("", response_model=list[VehicleRead])
def list_vehicles(company_id: UUID, db: DbSession): return vehicle_service.list_vehicles(db, company_id)

@router.post("", response_model=VehicleRead, status_code=status.HTTP_201_CREATED)
def create_vehicle(company_id: UUID, payload: VehicleCreate, db: DbSession):
    try: return vehicle_service.create_vehicle(db, company_id, payload)
    except IntegrityError:
        db.rollback(); raise HTTPException(409, "Registration plate already exists for this company")

@router.get("/{vehicle_id}", response_model=VehicleRead)
def get_vehicle(company_id: UUID, vehicle_id: UUID, db: DbSession): return found(db, company_id, vehicle_id)

@router.patch("/{vehicle_id}", response_model=VehicleRead)
def update_vehicle(company_id: UUID, vehicle_id: UUID, payload: VehicleUpdate, db: DbSession):
    try: return vehicle_service.update_vehicle(db, found(db, company_id, vehicle_id), payload)
    except IntegrityError:
        db.rollback(); raise HTTPException(409, "Registration plate already exists for this company")
