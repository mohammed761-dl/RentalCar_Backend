from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers import companies_router, customers_router, rentals_router, vehicles_router


app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(companies_router, prefix="/api/v1")
app.include_router(vehicles_router, prefix="/api/v1")
app.include_router(customers_router, prefix="/api/v1")
app.include_router(rentals_router, prefix="/api/v1")


@app.get("/")
def root():
    return {
        "message": "Welcome to Car Rental API"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
