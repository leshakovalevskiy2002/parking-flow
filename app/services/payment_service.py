from decimal import Decimal
from uuid import UUID

from asyncpg import UniqueViolationError
from sqlalchemy.exc import IntegrityError

from app.config.settings import app_settings
from app.core.enums import FineStatus, ParkingSessionStatus, PaymentPurpose
from app.domain.errors import (
    FineAlreadyPaidError,
    ParkingSessionAlreadyPaidError,
    ParkingSessionNotFinishedError,
    PaymentAlreadyExistsError,
    PaymentTargetNotFoundError,
)
from app.models import Payment, User
from app.services.payment_gateway import (
    PaymentChargeRequest,
    PaymentGateway,
    build_payment_gateway,
)
from app.uow import UnitOfWork

DEFAULT_CURRENCY = app_settings.default_currency


class PaymentService:
    def __init__(self, uow: UnitOfWork, gateway: PaymentGateway | None = None) -> None:
        self.uow = uow
        self.gateway = gateway or build_payment_gateway()

    async def pay_parking_session(
        self, user: User, session_id: UUID, idempotency_key: str
    ) -> Payment:
        existing = await self.uow.payments.get_by_idempotency_key(idempotency_key)
        if existing is not None:
            return existing

        session = await self.uow.parking_sessions.lock_by_id(session_id)
        if session is None or session.user_id != user.id:
            raise PaymentTargetNotFoundError(str(session_id))

        if session.status == ParkingSessionStatus.ACTIVE or session.total_cost is None:
            raise ParkingSessionNotFinishedError(str(session_id))
        if session.status == ParkingSessionStatus.PAID:
            raise ParkingSessionAlreadyPaidError(str(session_id))

        session.status = ParkingSessionStatus.PAID

        return await self._settle(
            user=user,
            purpose=PaymentPurpose.PARKING_SESSION,
            target_id=session_id,
            amount=session.total_cost,
            idempotency_key=idempotency_key,
        )

    async def pay_fine(self, user: User, fine_id: UUID, idempotency_key: str) -> Payment:
        existing = await self.uow.payments.get_by_idempotency_key(idempotency_key)
        if existing is not None:
            return existing

        fine = await self.uow.fines.lock_by_id(fine_id)
        if fine is None:
            raise PaymentTargetNotFoundError(str(fine_id))

        if fine.status == FineStatus.PAID:
            raise FineAlreadyPaidError(str(fine_id))

        fine.status = FineStatus.PAID

        return await self._settle(
            user=user,
            purpose=PaymentPurpose.FINE,
            target_id=fine_id,
            amount=fine.amount,
            idempotency_key=idempotency_key,
        )

    async def _settle(
        self,
        user: User,
        purpose: PaymentPurpose,
        target_id: UUID,
        amount: Decimal,
        idempotency_key: str,
    ) -> Payment:
        payment = await self._create_pending(
            user=user,
            purpose=purpose,
            target_id=target_id,
            amount=amount,
            idempotency_key=idempotency_key,
        )

        result = await self.gateway.charge(
            PaymentChargeRequest(
                user_id=user.id,
                purpose=purpose,
                target_id=target_id,
                amount=amount,
                currency=payment.currency,
                idempotency_key=idempotency_key,
            )
        )

        return await self.uow.payments.mark_succeeded(
            payment, provider_payment_id=result.provider_payment_id, paid_at=result.paid_at
        )

    async def _create_pending(
        self,
        user: User,
        purpose: PaymentPurpose,
        target_id: UUID,
        amount: Decimal,
        idempotency_key: str,
    ) -> Payment:
        try:
            return await self.uow.payments.create_pending(
                user_id=user.id,
                purpose=purpose,
                target_id=target_id,
                amount=amount,
                currency=DEFAULT_CURRENCY,
                idempotency_key=idempotency_key,
            )
        except IntegrityError as exc:
            await self.uow.rollback()

            if exc.orig is None:
                raise

            original_exception = exc.orig.__cause__

            if isinstance(original_exception, UniqueViolationError):
                constraint_name = getattr(original_exception, "constraint_name", None)

                if constraint_name == "uq_active_payment_per_target":
                    raise PaymentAlreadyExistsError(str(target_id)) from exc
            raise
