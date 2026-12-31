from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends

from app.config.settings import async_session_maker
from app.services.auth_service import AuthService
from app.services.fine_service import FineService
from app.services.parking_place_service import ParkingPlaceService
from app.services.parking_session_service import ParkingSessionService
from app.services.payment_service import PaymentService
from app.services.rate_service import RateService
from app.services.violation_type_service import ViolationTypeService
from app.uow import UnitOfWork


async def get_unit_of_work() -> AsyncIterator[UnitOfWork]:
    async with UnitOfWork(async_session_maker) as uow:
        yield uow


async def get_auth_service(
    uow: Annotated[UnitOfWork, Depends(get_unit_of_work)],
) -> AuthService:
    return AuthService(uow)


async def get_parking_place_service(
    uow: Annotated[UnitOfWork, Depends(get_unit_of_work)],
) -> ParkingPlaceService:
    return ParkingPlaceService(uow)


async def get_rate_service(uow: Annotated[UnitOfWork, Depends(get_unit_of_work)]) -> RateService:
    return RateService(uow)


async def get_parking_session_service(
    uow: Annotated[UnitOfWork, Depends(get_unit_of_work)],
) -> ParkingSessionService:
    return ParkingSessionService(uow)


async def get_fine_service(
    uow: Annotated[UnitOfWork, Depends(get_unit_of_work)],
) -> FineService:
    return FineService(uow)


async def get_violation_type_service(
    uow: Annotated[UnitOfWork, Depends(get_unit_of_work)],
) -> ViolationTypeService:
    return ViolationTypeService(uow)


async def get_payment_service(
    uow: Annotated[UnitOfWork, Depends(get_unit_of_work)],
) -> PaymentService:
    return PaymentService(uow)


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
FineServiceDep = Annotated[FineService, Depends(get_fine_service)]
ParkingPlaceServiceDep = Annotated[ParkingPlaceService, Depends(get_parking_place_service)]
ParkingSessionServiceDep = Annotated[ParkingSessionService, Depends(get_parking_session_service)]
PaymentServiceDep = Annotated[PaymentService, Depends(get_payment_service)]
RateServiceDep = Annotated[RateService, Depends(get_rate_service)]
ViolationTypeServiceDep = Annotated[ViolationTypeService, Depends(get_violation_type_service)]
