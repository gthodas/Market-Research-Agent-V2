"""Custom exceptions for financial data validation."""


class FinancialDataError(ValueError):
    """Base exception for invalid financial data."""


class NotDateTimeIndexError(FinancialDataError):
    """Raised when the DataFrame index is not a DatetimeIndex."""


class UnsortedIndexError(FinancialDataError):
    """Raised when the DataFrame index is not sorted chronologically."""


class InvalidDateIndexError(FinancialDataError):
    """Raised when the DataFrame index contains invalid dates."""


class DuplicateDatesError(FinancialDataError):
    """Raised when the DataFrame index contains duplicate dates."""


class AdjCloseNotExistError(FinancialDataError):
    """Raised when adjusted-close price data is missing."""


class AdjCloseTypeError(FinancialDataError):
    """Raised when adjusted-close prices are not numeric."""


class AdjCloseNumericalError(FinancialDataError):
    """Raised when adjusted-close prices contain invalid numeric values."""


class AdjCloseLengthError(FinancialDataError):
    """Raised when adjusted-close data has insufficient observations."""