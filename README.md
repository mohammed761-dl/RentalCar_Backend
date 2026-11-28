# RentalCar Backend

FastAPI backend for a car-rental management system. This first version follows the client's paper rental contract: vehicle, drivers, rental dates, mileage, fuel, price, deposits, and payments.

For a concise handoff to another developer or AI agent, read [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md).

## Current scope

The implemented first-version entities are:

- `Company`: rental agency and future tenant/workspace.
- `Vehicle`: a car owned by a company.
- `Customer`: a person who may be the first or second driver.
- `Rental`: the rental contract.
- `RentalDriver`: identifies primary and secondary drivers for a rental.
- `Payment`: deposit, payment, or refund for a rental.

Future modules such as authentication, reservations, branches, maintenance, invoices, documents, and reports are intentionally out of scope for now.

## Latest backend update

The first rental workflow is now available for Bruno testing:

- Vehicle and customer create/list/read/update operations.
- Rental creation with automatic primary-driver creation.
- Secondary-driver add, list, and remove operations.
- Payment creation, list, and status/reference update operations.
- Rental lifecycle operations: start, pickup, extend, return, complete, cancel, and mark overdue.
- JSON endpoints for contract data and receipt data.
- Rental overlap validation for open rentals on the same vehicle.

## Architecture

The project is a **modular monolith**: one FastAPI application and one PostgreSQL database. It is not microservices. Modules are separated internally so the project can grow safely without the deployment and networking complexity of microservices.

```mermaid
flowchart LR
    Client[Frontend / Bruno] --> Router[Router / Controller]
    Router --> Schema[Pydantic schema]
    Router --> Service[Business service]
    Service --> Model[SQLAlchemy model]
    Model --> Database[(PostgreSQL)]
    Service --> Router
    Router --> Client
```

- `routers`: HTTP paths, status codes, and request handling.
- `schemas`: validates request data and shapes response data.
- `services`: business rules, calculations, availability checks, and database operations.
- `models`: database tables and relationships.
- `db`: database engine, session dependency, and shared SQLAlchemy base.
- `alembic`: versioned database migrations.

## Project structure

```text
RentalCar_Backend/
|-- app/
|   |-- main.py                   # FastAPI app and router registration
|   |-- core/config.py            # .env settings
|   |-- db/
|   |   |-- base.py               # Shared SQLAlchemy Base
|   |   `-- database.py           # PostgreSQL engine and get_db dependency
|   |-- models/                   # Company, Vehicle, Customer, Rental, Driver, Payment
|   |-- schemas/                  # API request and response validation
|   |-- services/                 # Business logic per module
|   `-- routers/                  # HTTP controllers per module
|-- alembic/
|   |-- env.py
|   `-- versions/
|       |-- 20261128_0001_create_companies.py
|       `-- c2985e347af2_create_core_rental_tables.py
|-- alembic.ini
|-- requirements.txt
`-- .env                          # Never commit this file
```

## Database

The migrations create these tables:

- `companies`
- `vehicles`
- `customers`
- `rentals`
- `rental_drivers`
- `payments`

Important rules already enforced:

- A registration plate is unique within one company.
- A contract number is unique within one company.
- Expected return time must be after departure time.
- A rental's historical daily price remains on the rental record.
- Amounts use PostgreSQL `NUMERIC`, not floating-point values.
- A rental creates its primary-driver record automatically; add only the second driver afterwards.

## Run locally

Create `.env`:

```env
PROJECT_NAME=RentalCar_Backend
DATABASE_URL=postgresql+psycopg://USER:PASSWORD@HOST:PORT/DATABASE_NAME
SECRET_KEY=replace-with-a-long-random-secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
FRONTEND_URL=http://localhost:5173
```

Apply migrations and run the API:

```powershell
venv\Scripts\alembic.exe upgrade head
venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open Swagger at `http://127.0.0.1:8000/docs`.

## API endpoints

There is no authentication yet. Until it is added, `company_id` in the URL scopes each resource request.

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | API welcome message. |
| `GET` | `/health` | Health check. |
| `GET` | `/docs` | Swagger UI documentation. |
| `POST`, `GET` | `/api/v1/companies` | Create or list companies. |
| `GET`, `PATCH` | `/api/v1/companies/{company_id}` | Read or update a company. |
| `POST` | `/api/v1/companies/{company_id}/deactivate` | Deactivate a company. |
| `POST`, `GET` | `/api/v1/companies/{company_id}/vehicles` | Create or list vehicles. |
| `GET`, `PATCH` | `/api/v1/companies/{company_id}/vehicles/{vehicle_id}` | Read or update a vehicle. |
| `POST`, `GET` | `/api/v1/companies/{company_id}/customers` | Create or list customers. |
| `GET`, `PATCH` | `/api/v1/companies/{company_id}/customers/{customer_id}` | Read or update a customer. |
| `POST`, `GET` | `/api/v1/companies/{company_id}/rentals` | Create or list rentals. |
| `GET`, `PATCH` | `/api/v1/companies/{company_id}/rentals/{rental_id}` | Read or update a rental. |
| `POST` | `/api/v1/companies/{company_id}/rentals/{rental_id}/start` | Start the rental and mark the vehicle rented. |
| `POST` | `/api/v1/companies/{company_id}/rentals/{rental_id}/pickup` | Record pickup mileage, fuel, and condition. |
| `POST` | `/api/v1/companies/{company_id}/rentals/{rental_id}/extend` | Extend expected return time after availability validation. |
| `POST` | `/api/v1/companies/{company_id}/rentals/{rental_id}/return` | Record return mileage, fuel, condition, and extra fees. |
| `POST` | `/api/v1/companies/{company_id}/rentals/{rental_id}/complete` | Complete a returned rental and make the vehicle available. |
| `POST` | `/api/v1/companies/{company_id}/rentals/{rental_id}/cancel` | Cancel a draft rental. |
| `POST` | `/api/v1/companies/{company_id}/rentals/{rental_id}/mark-overdue` | Mark an active rental overdue. |
| `POST`, `GET` | `/api/v1/companies/{company_id}/rentals/{rental_id}/drivers` | Add or list drivers. |
| `DELETE` | `/api/v1/companies/{company_id}/rentals/{rental_id}/drivers/{driver_id}` | Remove a secondary driver. |
| `POST`, `GET` | `/api/v1/companies/{company_id}/rentals/{rental_id}/payments` | Add or list payments. |
| `PATCH` | `/api/v1/companies/{company_id}/rentals/{rental_id}/payments/{payment_id}` | Change payment status or reference. |
| `GET` | `/api/v1/companies/{company_id}/rentals/{rental_id}/contract-data` | Get contract data as JSON. |
| `GET` | `/api/v1/companies/{company_id}/rentals/{rental_id}/receipt-data` | Get receipt data as JSON. |

## Bruno test order

Set `baseUrl` to `http://127.0.0.1:8000`. Save IDs returned by each request as `companyId`, `vehicleId`, `primaryCustomerId`, `secondaryCustomerId`, and `rentalId`.

Use `Content-Type: application/json` on every `POST` and `PATCH` request with a JSON body. The API is unauthenticated for now.

### 0. Confirm the API is running

```http
GET {{baseUrl}}/health
```

### 1. Create a company

`POST {{baseUrl}}/api/v1/companies`

```json
{
  "name": "Encora Car",
  "phone": "0634942028",
  "address": "Tangier"
}
```

### 2. Create a vehicle

`POST {{baseUrl}}/api/v1/companies/{{companyId}}/vehicles`

```json
{
  "registration_plate": "25317-D-40",
  "brand": "PEUGEOT",
  "model": "208",
  "current_mileage": 90883,
  "daily_price": 250,
  "status": "available"
}
```

### 3. Create the primary customer

`POST {{baseUrl}}/api/v1/companies/{{companyId}}/customers`

```json
{
  "full_name": "Bekadim Fouad",
  "birth_date": "1994-12-04",
  "nationality": "Moroccan",
  "address": "Tangier",
  "phone": "0693696814",
  "driving_licence_number": "11406329",
  "driving_licence_issued_at": "2022-03-23",
  "passport_number": "",
  "national_id_number": "R361653",
  "national_id_issued_at": "2021-11-08"
}
```

Create the second driver with the same endpoint and save `secondaryCustomerId`.

### 4. Create a rental

`POST {{baseUrl}}/api/v1/companies/{{companyId}}/rentals`

```json
{
  "vehicle_id": "{{vehicleId}}",
  "primary_customer_id": "{{primaryCustomerId}}",
  "contract_number": "4576648615",
  "departure_at": "2026-11-09T22:00:00+01:00",
  "expected_return_at": "2026-11-10T22:00:00+01:00",
  "delivery_location": "Tangier",
  "return_location": "Tangier",
  "insurance_type": "all risk",
  "daily_price": 250,
  "extra_fees": 0,
  "has_gps": true,
  "has_air_conditioning": true
}
```

### 5. Add the second driver

`POST {{baseUrl}}/api/v1/companies/{{companyId}}/rentals/{{rentalId}}/drivers`

```json
{
  "customer_id": "{{secondaryCustomerId}}",
  "driver_type": "secondary"
}
```

### 6. Add a deposit/payment

`POST {{baseUrl}}/api/v1/companies/{{companyId}}/rentals/{{rentalId}}/payments`

```json
{
  "amount": 250,
  "payment_type": "payment",
  "payment_method": "cash",
  "status": "completed"
}
```

After the payment, get the rental again to see its recalculated `advance_amount` and `remaining_amount`.

### 7. Rental lifecycle

Start the rental:

```http
POST {{baseUrl}}/api/v1/companies/{{companyId}}/rentals/{{rentalId}}/start
```

Record pickup:

```http
POST {{baseUrl}}/api/v1/companies/{{companyId}}/rentals/{{rentalId}}/pickup
Content-Type: application/json
```

```json
{
  "pickup_mileage": 90883,
  "pickup_fuel_level": 50,
  "pickup_condition_notes": "No visible damage"
}
```

To extend a rental, send a later return time:

```json
{
  "expected_return_at": "2026-11-11T22:00:00+01:00"
}
```

Record return:

```http
POST {{baseUrl}}/api/v1/companies/{{companyId}}/rentals/{{rentalId}}/return
Content-Type: application/json
```

```json
{
  "actual_return_at": "2026-11-10T21:30:00+01:00",
  "return_mileage": 91020,
  "return_fuel_level": 45,
  "return_condition_notes": "Returned in good condition",
  "extra_fees": 0
}
```

Then complete it:

```http
POST {{baseUrl}}/api/v1/companies/{{companyId}}/rentals/{{rentalId}}/complete
```

Only a `draft` rental can be cancelled. Only an `active` or `overdue` rental can be returned or completed.

## Next target

1. Create a Bruno collection file and automated API tests.
2. Add authentication and replace URL-supplied tenant scoping with authenticated tenant context.
3. Add real PDF generation, signatures, uploaded files, and inspection photos.
4. Add reservation, inspection/damage, maintenance, branch, and invoice modules incrementally.
