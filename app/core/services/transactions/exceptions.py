from __future__ import annotations

from app.core.domain.commons.exceptions import BaseExceptionError


class CheckoutError(BaseExceptionError):
    def __init__(self, message: str = "CHECKOUT_ERROR", status_code: int = 400) -> None:
        super().__init__(message=message, status_code=status_code)


class StripeSessionError(CheckoutError):
    def __init__(self, message: str = "STRIPE_SESSION_ERROR") -> None:
        super().__init__(message=message, status_code=502)


class WebhookConfigError(CheckoutError):
    def __init__(self, message: str = "STRIPE_WEBHOOK_NOT_CONFIGURED") -> None:
        super().__init__(message=message, status_code=503)


class WebhookSignatureError(CheckoutError):
    def __init__(self, message: str = "INVALID_STRIPE_SIGNATURE") -> None:
        super().__init__(message=message, status_code=400)


class WebhookProcessingError(CheckoutError):
    def __init__(self, message: str = "WEBHOOK_PROCESSING_FAILED") -> None:
        super().__init__(message=message, status_code=500)

