from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.company import Company
from app.models.enums import CompanyStatus
from app.schemas.company import CompanyCreate, CompanyUpdate


def create_company(db: Session, payload: CompanyCreate) -> Company:
    company = Company(**payload.model_dump())
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


def list_companies(db: Session) -> list[Company]:
    statement = select(Company).order_by(Company.created_at.desc())
    return list(db.scalars(statement))


def get_company(db: Session, company_id: UUID) -> Company | None:
    return db.get(Company, company_id)


def update_company(
    db: Session, company: Company, payload: CompanyUpdate
) -> Company:
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(company, field, value)

    db.commit()
    db.refresh(company)
    return company


def deactivate_company(db: Session, company: Company) -> Company:
    company.status = CompanyStatus.INACTIVE
    db.commit()
    db.refresh(company)
    return company
