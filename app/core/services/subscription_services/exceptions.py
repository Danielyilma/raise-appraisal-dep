from __future__ import annotations

from app.core.domain.commons.exceptions import BaseExceptionError


class PlanNotFoundError(BaseExceptionError):
    def __init__(self, message: str = "PLAN_NOT_FOUND") -> None:
        super().__init__(message=message, status_code=404)


class SubscriptionNotFoundError(BaseExceptionError):
    def __init__(self, message: str = "SUBSCRIPTION_NOT_FOUND") -> None:
        super().__init__(message=message, status_code=404)


class SubscriptionAlreadyExistsError(BaseExceptionError):
    def __init__(self, message: str = "SUBSCRIPTION_ALREADY_EXISTS") -> None:
        super().__init__(message=message, status_code=409)


class StripeNotConfiguredError(BaseExceptionError):
    def __init__(self, message: str = "STRIPE_NOT_CONFIGURED") -> None:
        super().__init__(message=message, status_code=503)


class StripePlanSyncError(BaseExceptionError):
    def __init__(self, message: str = "STRIPE_PLAN_SYNC_FAILED") -> None:
        super().__init__(message=message, status_code=502)
