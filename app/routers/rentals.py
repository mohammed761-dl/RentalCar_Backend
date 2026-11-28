from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.payment import PaymentCreate, PaymentRead, PaymentUpdate
from app.schemas.rental import RentalCreate, RentalDriverCreate, RentalDriverRead, RentalExtension, RentalPickup, RentalRead, RentalReturn, RentalUpdate
from app.services import rental_service

router = APIRouter(prefix="/companies/{company_id}/rentals", tags=["Rentals"])
DbSession = Annotated[Session, Depends(get_db)]

def found(db: DbSession, company_id: UUID, rental_id: UUID):
    item = rental_service.get_rental(db, company_id, rental_id)
    if not item: raise HTTPException(404, "Rental not found")
    return item

def bad(action):
    try: return action()
    except ValueError as error: raise HTTPException(422, str(error))
    except IntegrityError:
        # A failed transaction cannot be reused until it is rolled back.
        raise HTTPException(409, "A record with these values already exists")

@router.get("", response_model=list[RentalRead])
def list_rentals(company_id: UUID, db: DbSession): return rental_service.list_rentals(db, company_id)

@router.post("", response_model=RentalRead, status_code=status.HTTP_201_CREATED)
def create_rental(company_id: UUID, payload: RentalCreate, db: DbSession): return bad(lambda: rental_service.create_rental(db, company_id, payload))

@router.get("/{rental_id}", response_model=RentalRead)
def get_rental(company_id: UUID, rental_id: UUID, db: DbSession): return found(db, company_id, rental_id)

@router.patch("/{rental_id}", response_model=RentalRead)
def update_rental(company_id: UUID, rental_id: UUID, payload: RentalUpdate, db: DbSession): return bad(lambda: rental_service.update_rental(db, found(db, company_id, rental_id), payload))

@router.post("/{rental_id}/start", response_model=RentalRead)
def start_rental(company_id: UUID, rental_id: UUID, db: DbSession): return bad(lambda: rental_service.start_rental(db, found(db, company_id, rental_id)))

@router.post("/{rental_id}/pickup", response_model=RentalRead)
def record_pickup(company_id: UUID, rental_id: UUID, payload: RentalPickup, db: DbSession): return bad(lambda: rental_service.record_pickup(db, found(db, company_id, rental_id), payload))

@router.post("/{rental_id}/extend", response_model=RentalRead)
def extend_rental(company_id: UUID, rental_id: UUID, payload: RentalExtension, db: DbSession): return bad(lambda: rental_service.extend_rental(db, found(db, company_id, rental_id), payload))

@router.post("/{rental_id}/return", response_model=RentalRead)
def record_return(company_id: UUID, rental_id: UUID, payload: RentalReturn, db: DbSession): return bad(lambda: rental_service.record_return(db, found(db, company_id, rental_id), payload))

@router.post("/{rental_id}/complete", response_model=RentalRead)
def complete_rental(company_id: UUID, rental_id: UUID, db: DbSession): return bad(lambda: rental_service.complete_rental(db, found(db, company_id, rental_id)))

@router.post("/{rental_id}/cancel", response_model=RentalRead)
def cancel_rental(company_id: UUID, rental_id: UUID, db: DbSession): return bad(lambda: rental_service.cancel_rental(db, found(db, company_id, rental_id)))

@router.post("/{rental_id}/mark-overdue", response_model=RentalRead)
def mark_overdue(company_id: UUID, rental_id: UUID, db: DbSession): return bad(lambda: rental_service.mark_overdue(db, found(db, company_id, rental_id)))

@router.get("/{rental_id}/drivers", response_model=list[RentalDriverRead])
def list_drivers(company_id: UUID, rental_id: UUID, db: DbSession): return rental_service.list_drivers(db, found(db, company_id, rental_id))

@router.post("/{rental_id}/drivers", response_model=RentalDriverRead, status_code=status.HTTP_201_CREATED)
def add_driver(company_id: UUID, rental_id: UUID, payload: RentalDriverCreate, db: DbSession): return bad(lambda: rental_service.add_driver(db, found(db, company_id, rental_id), payload))

@router.delete("/{rental_id}/drivers/{driver_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_driver(company_id: UUID, rental_id: UUID, driver_id: UUID, db: DbSession):
    bad(lambda: rental_service.remove_driver(db, found(db, company_id, rental_id), driver_id))

@router.get("/{rental_id}/payments", response_model=list[PaymentRead])
def list_payments(company_id: UUID, rental_id: UUID, db: DbSession): return rental_service.list_payments(db, found(db, company_id, rental_id))

@router.post("/{rental_id}/payments", response_model=PaymentRead, status_code=status.HTTP_201_CREATED)
def add_payment(company_id: UUID, rental_id: UUID, payload: PaymentCreate, db: DbSession): return bad(lambda: rental_service.add_payment(db, found(db, company_id, rental_id), payload))

@router.patch("/{rental_id}/payments/{payment_id}", response_model=PaymentRead)
def update_payment(company_id: UUID, rental_id: UUID, payment_id: UUID, payload: PaymentUpdate, db: DbSession): return bad(lambda: rental_service.update_payment(db, found(db, company_id, rental_id), payment_id, payload))

@router.get("/{rental_id}/contract-data")
def get_contract_data(company_id: UUID, rental_id: UUID, db: DbSession): return rental_service.contract_data(db, found(db, company_id, rental_id))

@router.get("/{rental_id}/receipt-data")
def get_receipt_data(company_id: UUID, rental_id: UUID, db: DbSession): return rental_service.receipt_data(db, found(db, company_id, rental_id))
