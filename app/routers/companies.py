from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.company import CompanyCreate, CompanyRead, CompanyUpdate
from app.services import company_service


router = APIRouter(prefix="/companies", tags=["Companies"])
DbSession = Annotated[Session, Depends(get_db)]


@router.post("", response_model=CompanyRead, status_code=status.HTTP_201_CREATED)
def create_company(payload: CompanyCreate, db: DbSession) -> CompanyRead:
    return company_service.create_company(db, payload)


@router.get("", response_model=list[CompanyRead])
def list_companies(db: DbSession) -> list[CompanyRead]:
    return company_service.list_companies(db)


@router.get("/{company_id}", response_model=CompanyRead)
def get_company(company_id: UUID, db: DbSession) -> CompanyRead:
    company = company_service.get_company(db, company_id)
    if company is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
    return company


@router.patch("/{company_id}", response_model=CompanyRead)
def update_company(
    company_id: UUID, payload: CompanyUpdate, db: DbSession
) -> CompanyRead:
    company = company_service.get_company(db, company_id)
    if company is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
    return company_service.update_company(db, company, payload)


@router.post("/{company_id}/deactivate", response_model=CompanyRead)
def deactivate_company(company_id: UUID, db: DbSession) -> CompanyRead:
    company = company_service.get_company(db, company_id)
    if company is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
    return company_service.deactivate_company(db, company)
