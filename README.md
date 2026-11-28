# RentalCar Backend

Backend API for a car-rental management system. The product will eventually support multiple rental agencies, vehicles, customers, rental contracts, payments, staff, reservations, maintenance, and reporting. It is being built incrementally so that the first working version stays understandable and reliable.

## Current scope

The first version focuses on the data printed on the client's rental contract. Its core business entities are:

- **Company**: a rental agency and future tenant/workspace.
- **Vehicle**: a car owned by a company.
- **Customer**: a person who can be a primary or secondary driver.
- **Rental**: the rental contract connecting a vehicle and customer.
- **RentalDriver**: identifies the first and second driver for a rental.
- **Payment**: a deposit, payment, or refund linked to a rental.

All six database models and their migrations are implemented. The **Company** HTTP module is available now; vehicle, customer, rental, rental-driver, and payment HTTP modules are the next milestones.

## Why the project starts small

The paper contract includes vehicle data, driver data, dates, mileage, fuel, price, deposit, and payment information. These must not be placed in one database table:

- A vehicle can appear in many rental contracts over time.
- A customer can rent many vehicles.
- A rental is the historical agreement for one customer and one vehicle at a specific time.
- Payments must remain separate because a rental can have a deposit, several payments, or a refund.

Starting with these entities gives us a usable foundation. Advanced features such as reservations, employees, branches, maintenance, invoices, notifications, and subscriptions will be added through new migrations after the core workflow works correctly.

## Architecture

This project uses a **modular monolith**, not microservices.

- One FastAPI application.
- One PostgreSQL database.
- One deployment unit.
- Clear internal modules so the application can grow without becoming disorganized.

Microservices would add unnecessary operational complexity at this stage: separate deployments, network calls, service discovery, distributed logging, and harder transactions. A modular monolith lets us build quickly while keeping clear boundaries. Individual modules can be extracted later only if there is a real need.

### Layer communication

```mermaid
flowchart LR
    Client[Frontend or API client] --> Router[Router / Controller]
    Router --> Schema[Schema validation]
    Router --> Service[Service]
    Service --> Model[SQLAlchemy model]
    Model --> Database[(PostgreSQL)]
    Service --> Router
    Router --> Client
```

The direction matters:

1. A client sends an HTTP request to a router.
2. The router validates the input using a Pydantic schema.
3. The router calls a service.
4. The service contains the business rules and uses SQLAlchemy models to read or write PostgreSQL.
5. The router returns a validated response schema.

Routers should stay small. They handle HTTP concerns such as paths, status codes, and `404` errors. Services contain business logic such as vehicle-availability checks, price calculation, contract lifecycle, and payment calculation. Models represent database tables and relationships.

## Current project structure

```text
RentalCar_Backend/
├── app/
│   ├── main.py                 # FastAPI application, CORS, router registration
│   ├── core/
│   │   └── config.py           # Settings loaded from .env
│   ├── db/
│   │   ├── base.py             # Shared SQLAlchemy Base class
│   │   └── database.py         # Engine, database session, get_db dependency
│   ├── models/
│   │   ├── enums.py            # Database/domain enums, currently CompanyStatus
│   │   ├── company.py          # Company SQLAlchemy table model
│   │   └── __init__.py         # Imports models for Alembic metadata discovery
│   ├── schemas/
│   │   ├── company.py          # CompanyCreate, CompanyUpdate, CompanyRead
│   │   └── __init__.py         # Schema exports
│   ├── services/
│   │   └── company_service.py  # Company business operations
│   ├── routers/
│   │   └── companies.py        # Company HTTP endpoints/controllers
│   └── utils/                  # Shared helpers; intentionally empty for now
├── alembic/
│   ├── env.py                  # Alembic configuration using app settings and models
│   └── versions/
│       └── 20261128_0001_create_companies.py
│                               # First database migration
├── alembic.ini                 # Alembic tool configuration
├── requirements.txt            # Python dependencies
└── .env                        # Local secrets and environment configuration; never commit
```

## Implemented module: Company

`Company` is the future tenant boundary: all company-owned records will include a `company_id`. This is necessary so Company A cannot access Company B's data once authentication is introduced.

The current model has:

- `id`: UUID primary key.
- `name`: required company name.
- `phone` and `address`: optional contact data.
- `status`: `active` or `inactive`.
- `created_at` and `updated_at`: audit timestamps.

The initial migration creates the PostgreSQL `companies` table and its `company_status` enum.

### Available API endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `POST` | `/api/v1/companies` | Create a company. |
| `GET` | `/api/v1/companies` | List companies. |
| `GET` | `/api/v1/companies/{company_id}` | Get one company. |
| `PATCH` | `/api/v1/companies/{company_id}` | Update company details or status. |
| `POST` | `/api/v1/companies/{company_id}/deactivate` | Soft-deactivate a company. |

Interactive API documentation is available at `/docs` while the server is running.

## Local setup

### Requirements

- Python and a virtual environment.
- PostgreSQL.
- A database named for this project.

### Environment variables

Create a `.env` file with values appropriate for your local environment:

```env
PROJECT_NAME=RentalCar_Backend
DATABASE_URL=postgresql+psycopg://USER:PASSWORD@HOST:PORT/DATABASE_NAME
SECRET_KEY=replace-with-a-long-random-secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
FRONTEND_URL=http://localhost:5173
```

Never commit `.env` or real credentials.

### Run the API

```powershell
venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` to use Swagger UI.

## Database migrations

Alembic records every database structure change as a versioned migration. Do not manually create production tables.

Apply all pending migrations:

```powershell
venv\Scripts\alembic.exe upgrade head
```

Check the active database version:

```powershell
venv\Scripts\alembic.exe current
```

When a new model is ready, create a migration, review it, then apply it:

```powershell
venv\Scripts\alembic.exe revision --autogenerate -m "create vehicles"
venv\Scripts\alembic.exe upgrade head
```

## Development roadmap

### Phase 1 — core rental workflow

1. Company module — database and API completed.
2. Vehicle, Customer, Rental, RentalDriver, and Payment — database models and migration completed.
3. Vehicle module — schemas, service, and API.
4. Customer module — schemas, service, and API; includes the driving licence and identity details required by the contract.
5. Rental, RentalDriver, and Payment modules — schemas, services, and APIs for contract dates, locations, mileage, fuel, drivers, deposits, and payments.
6. Enforce vehicle availability and prevent overlapping rentals.
7. Add automated tests for the modules and business rules.

### Future phases

- Authentication, users, roles, and server-side tenant isolation.
- Reservations before rental conversion.
- Vehicle inspections, damage reports, photos, and document generation.
- Branches, staff, maintenance, invoices, and reports.
- SaaS subscriptions, platform administration, notifications, and public booking.

## Important implementation rules

- Money uses `Decimal` / PostgreSQL numeric values, never floating-point values.
- Dates are stored with time-zone awareness where a time is needed.
- Historical rental prices, mileage, and payments are kept on the rental/payment records; changing a vehicle later must not alter an old contract.
- Future tenant IDs will come from authenticated server-side context, never from an untrusted frontend request.
- Business operations must be validated on the server, especially availability and payment totals.

## Verification performed

- Python compilation for the application and Alembic files succeeded.
- Alembic generated valid PostgreSQL SQL for the first migration.
- Migration `20261128_0001` was applied successfully.
- `GET /api/v1/companies` returned `200 OK`.
- OpenAPI documentation generation returned `200 OK`.
