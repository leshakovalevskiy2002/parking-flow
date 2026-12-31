from fastapi import Request, status
from starlette.responses import JSONResponse

from app.domain.errors import (
    AuthError,
    ExpiredTokenError,
    InactiveUserError,
    InvalidCredentialsError,
    ParkingPlaceAlreadyExistsError,
    ParkingPlaceError,
    ParkingPlaceIsOccupiedError,
    ParkingPlaceNotExistsError,
    ParkingSessionError,
    PaymentError,
    PaymentTargetNotFoundError,
    PaymentTargetNotPayableError,
    RateAlreadyExistsError,
    RateError,
    RateInUseError,
    RateNotExistsError,
    TokenCompromiseError,
    TokenRevokedError,
    TokenStorageUnavailableError,
    TokenValidationError,
    UserError,
    ViolationTypeError,
)


def _get_status_code_for_parking_place_error(exc: ParkingPlaceError) -> int:
    if isinstance(exc, ParkingPlaceAlreadyExistsError):
        return status.HTTP_400_BAD_REQUEST
    if isinstance(exc, ParkingPlaceNotExistsError):
        return status.HTTP_404_NOT_FOUND
    if isinstance(exc, ParkingPlaceIsOccupiedError):
        return status.HTTP_409_CONFLICT
    return status.HTTP_400_BAD_REQUEST


def _get_status_code_for_rate_error(exc: RateError) -> int:
    if isinstance(exc, RateAlreadyExistsError):
        return status.HTTP_400_BAD_REQUEST
    if isinstance(exc, RateNotExistsError):
        return status.HTTP_404_NOT_FOUND
    if isinstance(exc, RateInUseError):
        return status.HTTP_409_CONFLICT
    return status.HTTP_400_BAD_REQUEST


def _get_status_code_for_auth_error(exc: AuthError) -> int:
    if isinstance(exc, (ExpiredTokenError, InvalidCredentialsError, TokenValidationError)):
        return status.HTTP_401_UNAUTHORIZED
    if isinstance(exc, (TokenCompromiseError, TokenRevokedError)):
        return status.HTTP_401_UNAUTHORIZED
    if isinstance(exc, InactiveUserError):
        return status.HTTP_403_FORBIDDEN
    if isinstance(exc, TokenStorageUnavailableError):
        return status.HTTP_503_SERVICE_UNAVAILABLE
    return status.HTTP_400_BAD_REQUEST


def _get_status_code_for_payment_error(exc: PaymentError) -> int:
    if isinstance(exc, PaymentTargetNotFoundError):
        return status.HTTP_404_NOT_FOUND
    if isinstance(exc, PaymentTargetNotPayableError):
        return status.HTTP_409_CONFLICT
    return status.HTTP_400_BAD_REQUEST


async def parking_place_exception_handler(
    _request: Request, exc: ParkingPlaceError
) -> JSONResponse:
    return JSONResponse(
        status_code=_get_status_code_for_parking_place_error(exc),
        content={"detail": str(exc)},
    )


async def rate_exception_handler(_request: Request, exc: RateError) -> JSONResponse:
    return JSONResponse(
        status_code=_get_status_code_for_rate_error(exc),
        content={"detail": str(exc)},
    )


async def user_exception_handler(_request: Request, exc: UserError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": str(exc)},
    )


async def parking_session_exception_handler(
    _request: Request, exc: ParkingSessionError
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": str(exc)},
    )


async def auth_exception_handler(_request: Request, exc: AuthError) -> JSONResponse:
    headers = None
    if isinstance(
        exc,
        (
            ExpiredTokenError,
            InvalidCredentialsError,
            TokenValidationError,
            TokenCompromiseError,
            TokenRevokedError,
        ),
    ):
        headers = {"WWW-Authenticate": "Bearer"}

    return JSONResponse(
        status_code=_get_status_code_for_auth_error(exc),
        content={"detail": str(exc)},
        headers=headers,
    )


async def violation_type_exception_handler(
    _request: Request, exc: ViolationTypeError
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": str(exc)},
    )


async def payment_exception_handler(_request: Request, exc: PaymentError) -> JSONResponse:
    return JSONResponse(
        status_code=_get_status_code_for_payment_error(exc),
        content={"detail": str(exc)},
    )
