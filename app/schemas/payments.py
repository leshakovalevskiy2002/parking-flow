from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.core.enums import PaymentProvider, PaymentPurpose, PaymentStatus


class PaymentReceipt(BaseModel):
    id: UUID
    user_id: UUID
    purpose: PaymentPurpose
    target_id: UUID
    amount: Decimal
    currency: str
    status: PaymentStatus
    provider: PaymentProvider
    provider_payment_id: str | None
    idempotency_key: str
    paid_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class PaymentResponse(BaseModel):
    paid: bool
    receipt: PaymentReceipt
