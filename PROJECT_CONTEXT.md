# Project Context and Handoff

Read this file before changing the RentalCar backend. It is a concise handoff for another developer, Codex, or cloud agent.

## Product and current goal

This is a FastAPI backend for a car-rental company. The immediate goal is a small, contract-driven rental workflow based on the client's paper contract:

1. Create a company.
2. Add vehicles.
3. Add customers/drivers.
4. Create a rental contract.
5. Add the second driver when needed.
6. Record deposit and payments.
7. Start, pick up, return, and complete the rental.

This is **not** the final SaaS product yet. Reservations, authentication, staff, branches, maintenance, invoices, PDFs, signatures, documents, and reporting are future modules.

## Architecture decision

Use a **modular monolith**:

- One FastAPI application.
- One PostgreSQL database.
- One Alembic migration history.
- Internal layers: `routers -> schemas -> services -> models -> database`.

Do not introduce microservices at this stage.

## Technology and local commands

- Python / FastAPI
- SQLAlchemy 2.x
- PostgreSQL with `psycopg`
- Pydantic v2
- Alembic

Windows commands:

```powershell
venv\Scripts\python.exe -m uvicorn app.main:app --reload
venv\Scripts\alembic.exe current
venv\Scripts\alembic.exe upgrade head
venv\Scripts\python.exe -m compileall -q app alembic
```

Configuration is loaded from `.env`. Never expose or commit credentials.

## Implemented database schema

Migrations already exist and were applied in the development database:

1. `20261128_0001_create_companies.py`
2. `c2985e347af2_create_core_rental_tables.py`

Current tables:

- `companies`
- `vehicles`
- `customers`
- `rentals`
- `rental_drivers`
- `payments`

All company-owned core records include `company_id`, except child records that are scoped through their rental.

Important constraints:

- Vehicle registration plate is unique per company.
- Contract number is unique per company.
- Expected return must be after departure.
- UUIDs are primary keys.
- Money uses `NUMERIC(12,2)` / Python `Decimal`, never `float`.
- PostgreSQL enum values are lowercase, for example `available`, `draft`, and `completed`.

## Implemented modules

### Company

- Model: `app/models/company.py`
- Schema: `app/schemas/company.py`
- Service: `app/services/company_service.py`
- Router: `app/routers/companies.py`

### Vehicle

- Model: `app/models/vehicle.py`
- Schema: `app/schemas/vehicle.py`
- Service: `app/services/vehicle_service.py`
- Router: `app/routers/vehicles.py`

### Customer

Customer includes contract-required licence, passport, CIN/national-ID, contact, nationality, and address fields.

- Model: `app/models/customer.py`
- Schema: `app/schemas/customer.py`
- Service: `app/services/customer_service.py`
- Router: `app/routers/customers.py`

### Rental, drivers, and payments

- Models: `app/models/rental.py`, `app/models/rental_driver.py`, `app/models/payment.py`
- Schemas: `app/schemas/rental.py`, `app/schemas/payment.py`
- Service: `app/services/rental_service.py`
- Router: `app/routers/rentals.py`

Creating a rental automatically adds the primary customer as a `primary` `RentalDriver`. Add only a second driver with the drivers endpoint.

## Current API

All routes use the `/api/v1` prefix. Full request examples are in `README.md`.

```text
POST/GET    /companies
GET/PATCH   /companies/{company_id}
POST        /companies/{company_id}/deactivate

POST/GET    /companies/{company_id}/vehicles
GET/PATCH   /companies/{company_id}/vehicles/{vehicle_id}

POST/GET    /companies/{company_id}/customers
GET/PATCH   /companies/{company_id}/customers/{customer_id}

POST/GET    /companies/{company_id}/rentals
GET/PATCH   /companies/{company_id}/rentals/{rental_id}
POST        /companies/{company_id}/rentals/{rental_id}/start
POST        /companies/{company_id}/rentals/{rental_id}/pickup
POST        /companies/{company_id}/rentals/{rental_id}/extend
POST        /companies/{company_id}/rentals/{rental_id}/return
POST        /companies/{company_id}/rentals/{rental_id}/complete
POST        /companies/{company_id}/rentals/{rental_id}/cancel
POST        /companies/{company_id}/rentals/{rental_id}/mark-overdue
GET/POST    /companies/{company_id}/rentals/{rental_id}/drivers
DELETE      /companies/{company_id}/rentals/{rental_id}/drivers/{driver_id}
GET/POST    /companies/{company_id}/rentals/{rental_id}/payments
PATCH       /companies/{company_id}/rentals/{rental_id}/payments/{payment_id}
GET         /companies/{company_id}/rentals/{rental_id}/contract-data
GET         /companies/{company_id}/rentals/{rental_id}/receipt-data
```

## Core business behavior currently implemented

- Creating or extending a rental checks for overlapping open rentals for the same vehicle.
- A vehicle cannot be rented when it is `inactive` or under `maintenance`.
- Starting a rental changes it to `active` and changes its vehicle to `rented`.
- Pickup records mileage, fuel level, and condition.
- Return records mileage, fuel level, condition, and optional extra fees.
- Completing a returned rental changes the vehicle back to `available`.
- Only draft rentals can be cancelled.
- Payments recalculate `advance_amount` and `remaining_amount`.

## Important limitations and next work

Do not claim these are complete:

- No authentication, user accounts, roles, or secure tenant context yet. `company_id` is currently supplied in the URL and is only temporary development scoping.
- No automated test suite or committed Bruno collection yet.
- No real PDF generation, signature capture, uploaded documents, photos, or damage drawings.
- No reservation module; a rental is created directly.
- No deletion/archive endpoints for vehicles or customers.
- No pagination, search, or reporting.

Recommended next work order:

1. Add pytest API tests, especially availability and tenant-scope tests.
2. Commit a Bruno collection and environment file without credentials.
3. Add authentication, users, roles, and enforce the company context on the server.
4. Add inspection/damage and document/PDF modules.
5. Add reservations, branches, maintenance, invoices, and reporting incrementally.

## Change rules for future agents

- Read `README.md` and this file before changing code.
- Do not rewrite the project as microservices.
- Add a new Alembic migration for every schema change; never edit an applied migration.
- Keep business logic in `services`, not routers.
- Keep routers thin and validate I/O with Pydantic schemas.
- Preserve contract history: do not make old rentals depend on a vehicle's current daily price or mileage.
- Run compile checks and relevant tests after changes.
