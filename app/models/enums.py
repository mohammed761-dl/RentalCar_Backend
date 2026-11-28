from enum import Enum


def enum_values(enum_class: type[Enum]) -> list[str]:
    """Persist enum values (for example, `available`) instead of member names."""
    return [member.value for member in enum_class]


class CompanyStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class VehicleStatus(str, Enum):
    AVAILABLE = "available"
    RENTED = "rented"
    MAINTENANCE = "maintenance"
    INACTIVE = "inactive"


class RentalStatus(str, Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    OVERDUE = "overdue"


class DriverType(str, Enum):
    PRIMARY = "primary"
    SECONDARY = "secondary"


class PaymentType(str, Enum):
    DEPOSIT = "deposit"
    PAYMENT = "payment"
    REFUND = "refund"


class PaymentMethod(str, Enum):
    CASH = "cash"
    CARD = "card"
    BANK_TRANSFER = "bank_transfer"


class PaymentStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"
    VOIDED = "voided"
