class FinancialDataError(ValueError):
    pass
class NotDateTimeIndexError(FinancialDataError):
    pass
class UnsortedIndexError(FinancialDataError):
    pass
class AdjCloseNotExistError(FinancialDataError):
    pass

class AdjCloseTypeError(FinancialDataError):
    pass
class AdjCloseNumericalError(FinancialDataError):
    pass
class AdjCloseLengthError(FinancialDataError):
    pass
class InvalidDateIndexError(FinancialDataError):
    pass

class DuplicateDatesError(FinancialDataError):
    pass