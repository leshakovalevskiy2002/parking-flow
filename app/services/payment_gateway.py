from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from typing import Protocol
from uuid import UUID, uuid4

from app.core.enums import PaymentProvider, PaymentPurpose


@dataclass(frozen=True)
class PaymentChargeRequest:
    user_id: UUID
    purpose: PaymentPurpose
    target_id: UUID
    amount: Decimal
    currency: str
    idempotency_key: str


@dataclass(frozen=True)
class PaymentChargeResult:
    provider: PaymentProvider
    provider_payment_id: str
    paid_at: datetime


class PaymentGateway(Protocol):
    """Abstract payment gateway"""

    provider: PaymentProvider

    async def charge(self, request: PaymentChargeRequest) -> PaymentChargeResult: ...


class InternalPaymentGateway:
    """Internal provider: the payment is considered successful immediately."""

    provider = PaymentProvider.INTERNAL

    async def charge(self, request: PaymentChargeRequest) -> PaymentChargeResult:
        return PaymentChargeResult(
            provider=self.provider,
            provider_payment_id=f"internal-{uuid4()}",
            paid_at=datetime.now(UTC),
        )


def build_payment_gateway() -> PaymentGateway:
    return InternalPaymentGateway()
