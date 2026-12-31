from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, status

from app.api.v1.security import get_current_active_user
from app.dependencies import PaymentServiceDep
from app.models import User
from app.schemas.payments import PaymentReceipt, PaymentResponse

router = APIRouter(tags=["payments"], prefix="/payments")


@router.post(
    "/parking-sessions/{session_id}",
    response_model=PaymentResponse,
    status_code=status.HTTP_200_OK,
)
async def pay_parking_session(
    session_id: UUID,
    user: Annotated[User, Depends(get_current_active_user)],
    payments_service: PaymentServiceDep,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", max_length=64)],
):
    payment = await payments_service.pay_parking_session(user, session_id, idempotency_key)
    return PaymentResponse(paid=True, receipt=PaymentReceipt.model_validate(payment))


@router.post(
    "/fines/{fine_id}",
    response_model=PaymentResponse,
    status_code=status.HTTP_200_OK,
)
async def pay_fine(
    fine_id: UUID,
    user: Annotated[User, Depends(get_current_active_user)],
    payments_service: PaymentServiceDep,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", max_length=64)],
):
    payment = await payments_service.pay_fine(user, fine_id, idempotency_key)
    return PaymentResponse(paid=True, receipt=PaymentReceipt.model_validate(payment))
