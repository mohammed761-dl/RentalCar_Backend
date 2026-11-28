from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.customer import CustomerCreate, CustomerRead, CustomerUpdate
from app.services import customer_service

router = APIRouter(prefix="/companies/{company_id}/customers", tags=["Customers"])
DbSession = Annotated[Session, Depends(get_db)]

def found(db: DbSession, company_id: UUID, customer_id: UUID):
    item = customer_service.get_customer(db, company_id, customer_id)
    if not item: raise HTTPException(404, "Customer not found")
    return item

@router.get("", response_model=list[CustomerRead])
def list_customers(company_id: UUID, db: DbSession): return customer_service.list_customers(db, company_id)

@router.post("", response_model=CustomerRead, status_code=status.HTTP_201_CREATED)
def create_customer(company_id: UUID, payload: CustomerCreate, db: DbSession): return customer_service.create_customer(db, company_id, payload)

@router.get("/{customer_id}", response_model=CustomerRead)
def get_customer(company_id: UUID, customer_id: UUID, db: DbSession): return found(db, company_id, customer_id)

@router.patch("/{customer_id}", response_model=CustomerRead)
def update_customer(company_id: UUID, customer_id: UUID, payload: CustomerUpdate, db: DbSession): return customer_service.update_customer(db, found(db, company_id, customer_id), payload)
