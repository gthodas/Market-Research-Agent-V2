"""Download, validate, and clean market price data."""

from datetime import datetime

import pandas as pd
import yfinance as yf

from . import errors as er


class Data_Manager:

    def download_data_from_yf(
        self,
        data: list[str],
        start_date: str,
        end_date: str
    ) -> pd.DataFrame:
        """Download historical market data for the requested tickers.

        Args:
            data: List of ticker symbols.
            start_date: Start date in YYYY-MM-DD format.
            end_date: End date in YYYY-MM-DD format.

        Returns:
            Raw market data returned by yfinance.
        """

        if not isinstance(data, list):
            raise TypeError("data must be a list")

        if not data:
            raise ValueError("data cannot be empty")

        for item in data:
            if not isinstance(item, str):
                raise TypeError(
                    "Items in data must be strings"
                )

            if not item.strip():
                raise ValueError(
                    "Ticker symbols cannot be empty"
                )

        if len(data) != len(set(data)):
            raise ValueError(
                "Ticker symbols cannot contain duplicates"
            )

        if not isinstance(start_date, str):
            raise TypeError(
                "start_date must be a string"
            )

        if not isinstance(end_date, str):
            raise TypeError(
                "end_date must be a string"
            )

        try:
            parsed_start_date = datetime.strptime(
                start_date,
                "%Y-%m-%d"
            )

            parsed_end_date = datetime.strptime(
                end_date,
                "%Y-%m-%d"
            )

        except ValueError as exc:
            raise ValueError(
                "Dates must be in the format YYYY-MM-DD"
            ) from exc

        if parsed_start_date >= parsed_end_date:
            raise ValueError(
                "start_date must be earlier than end_date"
            )

        if parsed_end_date.date() > datetime.today().date():
            raise ValueError(
                "end_date cannot be in the future"
            )

        df = yf.download(
            data,
            start=parsed_start_date,
            end=parsed_end_date,
            auto_adjust=False,
            progress=False
        )

        if df.empty:
            raise ValueError(
                "Downloaded DataFrame is empty"
            )

        return df

    def isvalid(self, df: pd.DataFrame) -> bool:
        """Validate the structure and adjusted-close price data."""

        if not isinstance(df, pd.DataFrame):
            raise TypeError(
                "df must be a pandas DataFrame"
            )

        if not isinstance(df.index, pd.DatetimeIndex):
            raise er.NotDateTimeIndexError(
                "Invalid index type: expected a pandas DatetimeIndex."
            )

        if df.index.hasnans:
            raise er.InvalidDateIndexError(
                "The DatetimeIndex contains invalid dates (NaT)."
            )

        if df.index.has_duplicates:
            raise er.DuplicateDatesError(
                "The DatetimeIndex contains duplicate dates."
            )

        if not df.index.is_monotonic_increasing:
            raise er.UnsortedIndexError(
                "Invalid index order: dates must be sorted chronologically."
            )

        if "Adj Close" not in df.columns.get_level_values(0):
            raise er.AdjCloseNotExistError(
                "Missing required price field: 'Adj Close'."
            )

        adj_close = df["Adj Close"]

        for ticker in adj_close.columns:

            if not pd.api.types.is_any_real_numeric_dtype(
                adj_close[ticker]
            ):
                raise er.AdjCloseTypeError(
                    "Invalid data type: 'Adj Close' "
                    "must contain numeric values."
                )

            if (adj_close[ticker] <= 0).any():
                raise er.AdjCloseNumericalError(
                    "Invalid price data: 'Adj Close' "
                    "cannot contain zero or negative values."
                )

            if adj_close[ticker].count() < 2:
                raise er.AdjCloseLengthError(
                    "Insufficient data: 'Adj Close' "
                    "must contain at least two valid observations."
                )

        return True

    def clean_df(self, df: pd.DataFrame) -> pd.DataFrame:
        """Validate market data and return adjusted-close prices."""

        if not isinstance(df, pd.DataFrame):
            raise TypeError(
                "df must be a pandas DataFrame"
            )

        df = df.copy()

        if not isinstance(df.index, pd.DatetimeIndex):
            try:
                df.index = pd.to_datetime(df.index)

            except (TypeError, ValueError) as exc:
                raise er.NotDateTimeIndexError(
                    "Index values could not be converted to dates."
                ) from exc

        if not df.index.is_monotonic_increasing:
            df = df.sort_index()

        self.isvalid(df)

        clean_df = df["Adj Close"].dropna(
            how="all"
        )

        if clean_df.empty:
            raise ValueError(
                "No valid adjusted-close data remains after cleaning"
            )

        return clean_df