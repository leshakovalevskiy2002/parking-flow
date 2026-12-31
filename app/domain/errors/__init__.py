from app.domain.errors.auth import (
    AuthError,
    ExpiredTokenError,
    InactiveUserError,
    InvalidCredentialsError,
    TokenCompromiseError,
    TokenRevokedError,
    TokenStorageUnavailableError,
    TokenValidationError,
)
from app.domain.errors.base import DomainError
from app.domain.errors.parking_place import (
    ParkingPlaceAlreadyExistsError,
    ParkingPlaceError,
    ParkingPlaceIsOccupiedError,
    ParkingPlaceNotExistsError,
)
from app.domain.errors.parking_session import (
    CarAlreadyParkedError,
    CarIsParkedLegallyError,
    CarNotParkedError,
    NoFreePlaceError,
    ParkingSessionError,
)
from app.domain.errors.payment import (
    FineAlreadyPaidError,
    ParkingSessionAlreadyPaidError,
    ParkingSessionNotFinishedError,
    PaymentAlreadyExistsError,
    PaymentError,
    PaymentTargetNotFoundError,
    PaymentTargetNotPayableError,
)
from app.domain.errors.rate import (
    RateAlreadyExistsError,
    RateError,
    RateInUseError,
    RateNotExistsError,
)
from app.domain.errors.user import UserAlreadyExistsError, UserError
from app.domain.errors.violation_type import ViolationTypeError, ViolationTypeNotFoundError

__all__ = [
    "AuthError",
    "CarAlreadyParkedError",
    "CarIsParkedLegallyError",
    "CarNotParkedError",
    "DomainError",
    "ExpiredTokenError",
    "FineAlreadyPaidError",
    "InactiveUserError",
    "InvalidCredentialsError",
    "NoFreePlaceError",
    "ParkingPlaceAlreadyExistsError",
    "ParkingPlaceError",
    "ParkingPlaceIsOccupiedError",
    "ParkingPlaceNotExistsError",
    "ParkingSessionAlreadyPaidError",
    "ParkingSessionError",
    "ParkingSessionNotFinishedError",
    "PaymentAlreadyExistsError",
    "PaymentError",
    "PaymentTargetNotFoundError",
    "PaymentTargetNotPayableError",
    "RateAlreadyExistsError",
    "RateError",
    "RateInUseError",
    "RateNotExistsError",
    "TokenCompromiseError",
    "TokenRevokedError",
    "TokenStorageUnavailableError",
    "TokenValidationError",
    "UserAlreadyExistsError",
    "UserError",
    "ViolationTypeError",
    "ViolationTypeNotFoundError",
]
