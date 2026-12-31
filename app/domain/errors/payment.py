from app.domain.errors.base import DomainError


class PaymentError(DomainError):
    """Payment flow error"""


class PaymentTargetNotFoundError(PaymentError):
    code = "PAYMENT_TARGET_NOT_FOUND"

    def __init__(self, target_id: str) -> None:
        self.target_id = target_id
        super().__init__(f"Payment target `{target_id}` not found")


class PaymentAlreadyExistsError(PaymentError):
    code = "PAYMENT_ALREADY_EXISTS"

    def __init__(self, target_id: str) -> None:
        self.target_id = target_id
        super().__init__(f"Live payment for target `{target_id}` already exists")


class PaymentTargetNotPayableError(PaymentError):
    code = "PAYMENT_TARGET_NOT_PAYABLE"

    def __init__(self, detail: str) -> None:
        self.detail = detail
        super().__init__(detail)


class ParkingSessionNotFinishedError(PaymentTargetNotPayableError):
    code = "PARKING_SESSION_NOT_FINISHED"

    def __init__(self, session_id: str) -> None:
        super().__init__(f"Parking session `{session_id}` is not finished yet")


class ParkingSessionAlreadyPaidError(PaymentTargetNotPayableError):
    code = "PARKING_SESSION_ALREADY_PAID"

    def __init__(self, session_id: str) -> None:
        super().__init__(f"Parking session `{session_id}` is already paid")


class FineAlreadyPaidError(PaymentTargetNotPayableError):
    code = "FINE_ALREADY_PAID"

    def __init__(self, fine_id: str) -> None:
        super().__init__(f"Fine `{fine_id}` is already paid")
