from datetime import UTC, datetime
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
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import ParkingSessionStatus
from app.models.base import Base

if TYPE_CHECKING:
    from app.models.parking_place import ParkingPlace
    from app.models.rate import Rate
    from app.models.user import User


class ParkingSession(Base):
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), index=True)
    place_id: Mapped[UUID] = mapped_column(ForeignKey("parking_places.id", ondelete="RESTRICT"))
    rate_id: Mapped[UUID] = mapped_column(ForeignKey("rates.id", ondelete="RESTRICT"), index=True)
    car_number: Mapped[str] = mapped_column(String(16))

    start_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.now(UTC),
        server_default=func.now(),
    )
    end_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    total_cost: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    currency: Mapped[str] = mapped_column(String(3), default="USD", server_default=text("'USD'"))
    status: Mapped[ParkingSessionStatus] = mapped_column(
        Enum(ParkingSessionStatus, name="parking_session_status_enum"),
        server_default=ParkingSessionStatus.ACTIVE.value,
    )

    hourly_rate_snapshot: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    minimum_charge_snapshot: Mapped[Decimal] = mapped_column(Numeric(12, 2))

    user: Mapped["User"] = relationship(back_populates="parking_sessions")
    parking_place: Mapped["ParkingPlace"] = relationship(back_populates="parking_sessions")
    rate: Mapped["Rate"] = relationship(back_populates="parking_sessions")

    __table_args__ = (
        CheckConstraint("end_time IS NULL OR end_time >= start_time", name="end_after_start_time"),
        CheckConstraint("total_cost IS NULL OR total_cost > 0", name="ck_total_cost"),
        CheckConstraint("hourly_rate_snapshot > 0", name="ck_hourly_rate_snapshot"),
        CheckConstraint("minimum_charge_snapshot >= 0", name="ck_minimum_charge_snapshot"),
        CheckConstraint(
            "status = 'ACTIVE' OR end_time IS NOT NULL", name="ck_active_session_has_no_end_time"
        ),
        CheckConstraint(
            "status = 'ACTIVE' OR total_cost IS NOT NULL", name="ck_finished_session_has_cost"
        ),
        Index(
            "uq_active_session_per_car",
            "car_number",
            unique=True,
            postgresql_where=text("status = 'ACTIVE'"),
        ),
        Index(
            "uq_active_session_per_place",
            "place_id",
            unique=True,
            postgresql_where=text("status = 'ACTIVE'"),
        ),
    )

    @property
    def place_number(self):
        return self.parking_place.number

    @property
    def rate_name(self):
        return self.rate.name
