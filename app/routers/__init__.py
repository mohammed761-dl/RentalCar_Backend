from app.routers.companies import router as companies_router
from app.routers.customers import router as customers_router
from app.routers.rentals import router as rentals_router
from app.routers.vehicles import router as vehicles_router

__all__ = ["companies_router", "customers_router", "rentals_router", "vehicles_router"]
