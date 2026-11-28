from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.schemas.customer import CustomerCreate, CustomerUpdate


def list_customers(db: Session, company_id: UUID) -> list[Customer]:
    return list(db.scalars(select(Customer).where(Customer.company_id == company_id).order_by(Customer.created_at.desc())))


def get_customer(db: Session, company_id: UUID, customer_id: UUID) -> Customer | None:
    return db.scalar(select(Customer).where(Customer.company_id == company_id, Customer.id == customer_id))


def create_customer(db: Session, company_id: UUID, payload: CustomerCreate) -> Customer:
    customer = Customer(company_id=company_id, **payload.model_dump())
    db.add(customer); db.commit(); db.refresh(customer)
    return customer


def update_customer(db: Session, customer: Customer, payload: CustomerUpdate) -> Customer:
    for field, value in payload.model_dump(exclude_unset=True).items(): setattr(customer, field, value)
    db.commit(); db.refresh(customer)
    return customer
