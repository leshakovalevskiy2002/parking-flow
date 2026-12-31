from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Numeric,
    String,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import PaymentProvider, PaymentPurpose, PaymentStatus
from app.models.base import Base

if TYPE_CHECKING:
    from app.models.user import User


class Payment(Base):
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"))
    purpose: Mapped[PaymentPurpose] = mapped_column(
        Enum(PaymentPurpose, name="payment_purpose_enum")
    )
    target_id: Mapped[UUID] = mapped_column()
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    currency: Mapped[str] = mapped_column(String(3), default="USD", server_default=text("'USD'"))
    status: Mapped[PaymentStatus] = mapped_column(
        Enum(PaymentStatus, name="payment_status_enum"),
        server_default=PaymentStatus.PENDING.value,
        index=True,
    )
    provider: Mapped[PaymentProvider] = mapped_column(
        Enum(PaymentProvider, name="payment_provider_enum"),
        server_default=PaymentProvider.INTERNAL.value,
    )
    provider_payment_id: Mapped[str | None] = mapped_column(String(255))
    idempotency_key: Mapped[str] = mapped_column(String(64), unique=True)
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    failure_reason: Mapped[str | None] = mapped_column(String(255))

    user: Mapped["User"] = relationship(back_populates="payments")

    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_positive_payment_amount"),
        CheckConstraint(
            "status <> 'SUCCEEDED' OR paid_at IS NOT NULL", name="ck_succeeded_payment_has_paid_at"
        ),
        Index(
            "ix_payments_user_created",
            "user_id",
            "created",
        ),
        Index(
            "ix_payments_purpose_target",
            "purpose",
            "target_id",
        ),
        Index(
            "uq_succeeded_payment_per_target",
            "purpose",
            "target_id",
            unique=True,
            postgresql_where=text("status = 'SUCCEEDED'"),
        ),
        Index(
            "uq_active_payment_per_target",
            "purpose",
            "target_id",
            unique=True,
            postgresql_where=text("status = 'PENDING'"),
        ),
        Index(
            "uq_provider_payment_id",
            "provider",
            "provider_payment_id",
            unique=True,
            postgresql_where=text("provider_payment_id IS NOT NULL"),
        ),
    )
