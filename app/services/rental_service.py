from datetime import datetime
from decimal import Decimal
from math import ceil
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.models.enums import DriverType, PaymentStatus, PaymentType, RentalStatus, VehicleStatus
from app.models.payment import Payment
from app.models.rental import Rental
from app.models.rental_driver import RentalDriver
from app.models.vehicle import Vehicle
from app.schemas.payment import PaymentCreate, PaymentUpdate
from app.schemas.rental import RentalCreate, RentalDriverCreate, RentalExtension, RentalPickup, RentalReturn, RentalUpdate


def list_rentals(db: Session, company_id: UUID) -> list[Rental]:
    return list(db.scalars(select(Rental).where(Rental.company_id == company_id).order_by(Rental.departure_at.desc())))


def get_rental(db: Session, company_id: UUID, rental_id: UUID) -> Rental | None:
    return db.scalar(select(Rental).where(Rental.company_id == company_id, Rental.id == rental_id))


def _assert_available(db: Session, vehicle_id: UUID, start: datetime, end: datetime, exclude_id: UUID | None = None) -> None:
    statement = select(Rental.id).where(Rental.vehicle_id == vehicle_id, Rental.status.in_([RentalStatus.DRAFT, RentalStatus.ACTIVE, RentalStatus.OVERDUE]), Rental.departure_at < end, Rental.expected_return_at > start)
    if exclude_id: statement = statement.where(Rental.id != exclude_id)
    if db.scalar(statement): raise ValueError("Vehicle already has an overlapping rental")


def _total(start: datetime, end: datetime, daily_price: Decimal, extra_fees: Decimal) -> Decimal:
    days = max(1, ceil((end - start).total_seconds() / 86400))
    return daily_price * days + extra_fees


def create_rental(db: Session, company_id: UUID, payload: RentalCreate) -> Rental:
    vehicle = db.get(Vehicle, payload.vehicle_id)
    customer = db.get(Customer, payload.primary_customer_id)
    if not vehicle or vehicle.company_id != company_id: raise ValueError("Vehicle not found for this company")
    if not customer or customer.company_id != company_id: raise ValueError("Customer not found for this company")
    if vehicle.status in [VehicleStatus.INACTIVE, VehicleStatus.MAINTENANCE]: raise ValueError("Vehicle is not rentable")
    _assert_available(db, vehicle.id, payload.departure_at, payload.expected_return_at)
    price = payload.daily_price or vehicle.daily_price
    total = _total(payload.departure_at, payload.expected_return_at, price, payload.extra_fees)
    data = payload.model_dump(exclude={"daily_price"})
    rental = Rental(company_id=company_id, daily_price=price, total_price=total, remaining_amount=total, **data)
    db.add(rental); db.flush()
    db.add(RentalDriver(rental_id=rental.id, customer_id=customer.id, driver_type=DriverType.PRIMARY))
    db.commit(); db.refresh(rental)
    return rental


def update_rental(db: Session, rental: Rental, payload: RentalUpdate) -> Rental:
    data = payload.model_dump(exclude_unset=True)
    new_end = data.get("expected_return_at", rental.expected_return_at)
    if new_end <= rental.departure_at: raise ValueError("expected_return_at must be after departure_at")
    _assert_available(db, rental.vehicle_id, rental.departure_at, new_end, rental.id)
    for field, value in data.items(): setattr(rental, field, value)
    rental.total_price = _total(rental.departure_at, rental.expected_return_at, rental.daily_price, rental.extra_fees)
    _refresh_balance(db, rental)
    if rental.status == RentalStatus.ACTIVE: rental.vehicle.status = VehicleStatus.RENTED
    if rental.status in [RentalStatus.COMPLETED, RentalStatus.CANCELLED]: rental.vehicle.status = VehicleStatus.AVAILABLE
    db.commit(); db.refresh(rental)
    return rental


def start_rental(db: Session, rental: Rental) -> Rental:
    if rental.status != RentalStatus.DRAFT: raise ValueError("Only a draft rental can be started")
    rental.status = RentalStatus.ACTIVE
    rental.vehicle.status = VehicleStatus.RENTED
    db.commit(); db.refresh(rental)
    return rental


def record_pickup(db: Session, rental: Rental, payload: RentalPickup) -> Rental:
    if rental.status != RentalStatus.ACTIVE: raise ValueError("Rental must be active before pickup")
    if payload.pickup_mileage < rental.vehicle.current_mileage: raise ValueError("Pickup mileage cannot be below the vehicle mileage")
    for field, value in payload.model_dump().items(): setattr(rental, field, value)
    rental.vehicle.current_mileage = payload.pickup_mileage
    db.commit(); db.refresh(rental)
    return rental


def extend_rental(db: Session, rental: Rental, payload: RentalExtension) -> Rental:
    if rental.status not in [RentalStatus.DRAFT, RentalStatus.ACTIVE, RentalStatus.OVERDUE]: raise ValueError("Only open rentals can be extended")
    if payload.expected_return_at <= rental.expected_return_at: raise ValueError("New return time must be later than the current return time")
    _assert_available(db, rental.vehicle_id, rental.departure_at, payload.expected_return_at, rental.id)
    rental.expected_return_at = payload.expected_return_at
    rental.total_price = _total(rental.departure_at, rental.expected_return_at, rental.daily_price, rental.extra_fees)
    _refresh_balance(db, rental)
    db.commit(); db.refresh(rental)
    return rental


def record_return(db: Session, rental: Rental, payload: RentalReturn) -> Rental:
    if rental.status not in [RentalStatus.ACTIVE, RentalStatus.OVERDUE]: raise ValueError("Only active rentals can be returned")
    if payload.actual_return_at < rental.departure_at: raise ValueError("Return time cannot be before departure")
    if payload.return_mileage < (rental.pickup_mileage or rental.vehicle.current_mileage): raise ValueError("Return mileage cannot be below pickup mileage")
    for field, value in payload.model_dump(exclude={"extra_fees"}).items(): setattr(rental, field, value)
    if payload.extra_fees is not None: rental.extra_fees = payload.extra_fees
    rental.total_price = _total(rental.departure_at, rental.expected_return_at, rental.daily_price, rental.extra_fees)
    _refresh_balance(db, rental)
    rental.vehicle.current_mileage = payload.return_mileage
    db.commit(); db.refresh(rental)
    return rental


def complete_rental(db: Session, rental: Rental) -> Rental:
    if rental.status not in [RentalStatus.ACTIVE, RentalStatus.OVERDUE]: raise ValueError("Only active rentals can be completed")
    if rental.actual_return_at is None or rental.return_mileage is None: raise ValueError("Record the vehicle return before completing the rental")
    rental.status = RentalStatus.COMPLETED
    rental.vehicle.status = VehicleStatus.AVAILABLE
    db.commit(); db.refresh(rental)
    return rental


def cancel_rental(db: Session, rental: Rental) -> Rental:
    if rental.status not in [RentalStatus.DRAFT]: raise ValueError("Only draft rentals can be cancelled")
    rental.status = RentalStatus.CANCELLED
    db.commit(); db.refresh(rental)
    return rental


def mark_overdue(db: Session, rental: Rental) -> Rental:
    if rental.status != RentalStatus.ACTIVE: raise ValueError("Only active rentals can be marked overdue")
    rental.status = RentalStatus.OVERDUE
    db.commit(); db.refresh(rental)
    return rental


def list_drivers(db: Session, rental: Rental) -> list[RentalDriver]:
    return list(db.scalars(select(RentalDriver).where(RentalDriver.rental_id == rental.id)))


def add_driver(db: Session, rental: Rental, payload: RentalDriverCreate) -> RentalDriver:
    customer = db.get(Customer, payload.customer_id)
    if not customer or customer.company_id != rental.company_id: raise ValueError("Customer not found for this company")
    if payload.driver_type == DriverType.PRIMARY and payload.customer_id != rental.primary_customer_id: raise ValueError("Primary driver must be the rental primary customer")
    if db.scalar(select(RentalDriver).where(RentalDriver.rental_id == rental.id, RentalDriver.customer_id == payload.customer_id)): raise ValueError("Customer is already a driver on this rental")
    driver = RentalDriver(rental_id=rental.id, **payload.model_dump())
    db.add(driver); db.commit(); db.refresh(driver)
    return driver


def remove_driver(db: Session, rental: Rental, driver_id: UUID) -> None:
    driver = db.scalar(select(RentalDriver).where(RentalDriver.id == driver_id, RentalDriver.rental_id == rental.id))
    if not driver: raise ValueError("Driver not found")
    if driver.driver_type == DriverType.PRIMARY: raise ValueError("The primary driver cannot be removed")
    db.delete(driver); db.commit()


def list_payments(db: Session, rental: Rental) -> list[Payment]:
    return list(db.scalars(select(Payment).where(Payment.rental_id == rental.id).order_by(Payment.payment_date.desc())))


def _refresh_balance(db: Session, rental: Rental) -> None:
    payments = list(db.scalars(select(Payment).where(Payment.rental_id == rental.id, Payment.status == PaymentStatus.COMPLETED)))
    paid = sum((payment.amount if payment.payment_type != PaymentType.REFUND else -payment.amount for payment in payments), Decimal("0"))
    rental.advance_amount = paid
    rental.remaining_amount = max(Decimal("0"), rental.total_price - paid)


def add_payment(db: Session, rental: Rental, payload: PaymentCreate) -> Payment:
    data = payload.model_dump(exclude={"payment_date"})
    payment = Payment(rental_id=rental.id, **data)
    if payload.payment_date is not None: payment.payment_date = payload.payment_date
    db.add(payment); db.flush(); _refresh_balance(db, rental)
    db.commit(); db.refresh(payment)
    return payment


def update_payment(db: Session, rental: Rental, payment_id: UUID, payload: PaymentUpdate) -> Payment:
    payment = db.scalar(select(Payment).where(Payment.id == payment_id, Payment.rental_id == rental.id))
    if not payment: raise ValueError("Payment not found")
    for field, value in payload.model_dump(exclude_unset=True).items(): setattr(payment, field, value)
    _refresh_balance(db, rental)
    db.commit(); db.refresh(payment)
    return payment


def contract_data(db: Session, rental: Rental) -> dict:
    drivers = list_drivers(db, rental)
    return {"rental": rental, "vehicle": rental.vehicle, "primary_customer": rental.primary_customer, "drivers": drivers, "payments": list_payments(db, rental)}


def receipt_data(db: Session, rental: Rental) -> dict:
    return {"contract_number": rental.contract_number, "total_price": rental.total_price, "paid_amount": rental.advance_amount, "remaining_amount": rental.remaining_amount, "payments": list_payments(db, rental)}
