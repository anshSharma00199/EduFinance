class FinancialEngineError(Exception):
    def __init__(self, message: str, code: str = "FINANCIAL_ENGINE_ERROR", details: dict | None = None):
        self.message = message
        self.code = code
        self.details = details or {}
        super().__init__(message)


class InvalidInputError(FinancialEngineError):
    def __init__(self, message: str, field: str | None = None, details: dict | None = None):
        super().__init__(message, code="INVALID_INPUT", details={"field": field, **(details or {})})


class CalculationError(FinancialEngineError):
    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message, code="CALCULATION_ERROR", details=details)


class InsufficientDataError(FinancialEngineError):
    def __init__(self, message: str, missing_fields: list[str] | None = None, details: dict | None = None):
        super().__init__(message, code="INSUFFICIENT_DATA", details={"missing_fields": missing_fields or [], **(details or {})})


class CurrencyConversionError(FinancialEngineError):
    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message, code="CURRENCY_CONVERSION_ERROR", details=details)


class AmortizationError(FinancialEngineError):
    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message, code="AMORTIZATION_ERROR", details=details)


class ScenarioError(FinancialEngineError):
    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message, code="SCENARIO_ERROR", details=details)
