from typing import Self

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.config.settings import create_redis
from app.repositories.fine_repository import FineRepository
from app.repositories.parking_place_repository import ParkingPlaceRepository
from app.repositories.parking_session_repository import ParkingSessionRepository
from app.repositories.payment_repository import PaymentRepository
from app.repositories.rate_repository import RateRepository
from app.repositories.refresh_token_repository import RefreshTokenRepository
from app.repositories.user_repository import UserRepository
from app.repositories.violation_type_repository import ViolationTypeRepository


class UnitOfWork:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self.session_factory = session_factory
        self._session: AsyncSession | None = None

    async def __aenter__(self) -> Self:
        self._session = self.session_factory()

        self.users = UserRepository(self.session)
        self.parking_places = ParkingPlaceRepository(self.session)
        self.rates = RateRepository(self.session)
        self.parking_sessions = ParkingSessionRepository(self.session)
        self.fines = FineRepository(self.session)
        self.payments = PaymentRepository(self.session)
        self.violation_types = ViolationTypeRepository(self.session)
        self.refresh_tokens = RefreshTokenRepository(create_redis())

        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        try:
            if exc_type is None:
                await self.commit()
            else:
                await self.rollback()
        finally:
            await self.close()
            self._session = None

    @property
    def session(self) -> AsyncSession:
        if self._session is None:
            raise RuntimeError("UoW is not started")

        return self._session

    async def flush(self) -> None:
        await self.session.flush()

    async def commit(self) -> None:
        await self.session.commit()

    async def rollback(self) -> None:
        await self.session.rollback()

    async def close(self) -> None:
        await self.session.close()
