from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import PaymentProvider, PaymentPurpose, PaymentStatus
from app.models import Payment


class PaymentRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, payment_id: UUID) -> Payment | None:
        query = select(Payment).where(Payment.id == payment_id)
        result = await self.session.scalars(query)
        return result.one_or_none()

    async def get_by_idempotency_key(self, idempotency_key: str) -> Payment | None:
        query = select(Payment).where(Payment.idempotency_key == idempotency_key)
        result = await self.session.scalars(query)
        return result.one_or_none()

    async def create_pending(
        self,
        user_id: UUID,
        purpose: PaymentPurpose,
        target_id: UUID,
        amount: Decimal,
        currency: str,
        idempotency_key: str,
        provider: PaymentProvider = PaymentProvider.INTERNAL,
    ) -> Payment:
        payment = Payment(
            user_id=user_id,
            purpose=purpose,
            target_id=target_id,
            amount=amount,
            currency=currency,
            idempotency_key=idempotency_key,
            provider=provider,
            status=PaymentStatus.PENDING,
        )
        self.session.add(payment)
        await self.session.flush()
        return payment

    async def mark_succeeded(
        self, payment: Payment, provider_payment_id: str, paid_at: datetime
    ) -> Payment:
        payment.status = PaymentStatus.SUCCEEDED
        payment.provider_payment_id = provider_payment_id
        payment.paid_at = paid_at
        payment.failure_reason = None
        await self.session.flush()
        return payment
