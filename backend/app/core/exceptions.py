from uuid import UUID


class EduFinanceError(Exception):
    def __init__(
        self,
        code: str,
        message: str,
        details: dict | None = None,
        status_code: int = 400,
    ):
        self.code = code
        self.message = message
        self.details = details or {}
        self.status_code = status_code
        super().__init__(message)


class ValidationError(EduFinanceError):
    def __init__(self, message: str, details: dict | None = None):
        super().__init__(
            code="VALIDATION_ERROR",
            message=message,
            details=details,
            status_code=422,
        )


class NotFoundError(EduFinanceError):
    def __init__(self, resource: str, identifier: str | int | UUID):
        super().__init__(
            code="NOT_FOUND",
            message=f"{resource} not found",
            details={"resource": resource, "identifier": str(identifier)},
            status_code=404,
        )


class DatabaseError(EduFinanceError):
    def __init__(self, message: str, details: dict | None = None):
        super().__init__(
            code="DATABASE_ERROR",
            message=message,
            details=details,
            status_code=500,
        )


class ExternalAPIError(EduFinanceError):
    def __init__(self, service: str, message: str, details: dict | None = None):
        super().__init__(
            code="EXTERNAL_API_ERROR",
            message=f"External service error: {service} - {message}",
            details={"service": service, **(details or {})},
            status_code=502,
        )


class FinancialCalculationError(EduFinanceError):
    def __init__(self, message: str, details: dict | None = None):
        super().__init__(
            code="FINANCIAL_CALCULATION_ERROR",
            message=message,
            details=details,
            status_code=400,
        )


class ReportGenerationError(EduFinanceError):
    def __init__(self, message: str, details: dict | None = None):
        super().__init__(
            code="REPORT_GENERATION_ERROR",
            message=message,
            details=details,
            status_code=500,
        )
