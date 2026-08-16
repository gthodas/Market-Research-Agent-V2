"""Calculate returns, risk metrics, drawdowns, and rolling statistics."""

from numbers import Real

import numpy as np
import pandas as pd


class Calculations_Manager:
    """Perform financial calculations on adjusted-close price data."""

    @staticmethod
    def _validate_returns_df(df, required_metrics):
        """Validate a DataFrame produced by add_return_columns."""

        if not isinstance(df, pd.DataFrame):
            raise TypeError("df must be a pandas DataFrame")

        if df.empty:
            raise ValueError("df cannot be empty")

        if not isinstance(df.index, pd.DatetimeIndex):
            raise TypeError("df index must be a pandas DatetimeIndex")

        if not isinstance(df.columns, pd.MultiIndex):
            raise ValueError("df must have MultiIndex columns")

        available_metrics = set(
            df.columns.get_level_values(1)
        )

        missing_metrics = (
            set(required_metrics) - available_metrics
        )

        if missing_metrics:
            raise ValueError(
                f"Missing required metrics: "
                f"{sorted(missing_metrics)}"
            )

    def add_return_columns(self, df):
        """Add return and wealth metrics to adjusted-close prices."""

        if not isinstance(df, pd.DataFrame):
            raise TypeError("df must be a pandas DataFrame")

        if df.empty:
            raise ValueError("df cannot be empty")

        if not isinstance(df.index, pd.DatetimeIndex):
            raise TypeError(
                "df index must be a pandas DatetimeIndex"
            )

        if df.columns.has_duplicates:
            raise ValueError(
                "Ticker columns cannot contain duplicates"
            )

        adj_close = df.copy()

        tickers = adj_close.columns

        metrics = [
            "Adj Close",
            "Simple Return",
            "Log Return",
            "Wealth Index",
            "Cumulative Return"
        ]

        new_columns = pd.MultiIndex.from_product(
            [tickers, metrics],
            names=["Tickers", "Metric"]
        )

        new_df = pd.DataFrame(
            index=adj_close.index,
            columns=new_columns
        )

        for ticker in tickers:

            prices = adj_close[ticker]

            if not pd.api.types.is_any_real_numeric_dtype(prices):
                raise TypeError(
                    f"{ticker} prices must be numeric"
                )

            valid_prices = prices.dropna()

            if len(valid_prices) < 2:
                raise ValueError(
                    f"{ticker} must contain at least "
                    "two valid prices"
                )

            if (valid_prices <= 0).any():
                raise ValueError(
                    f"{ticker} prices must be positive"
                )

            simple_returns = prices.pct_change(
                fill_method=None
            )

            log_returns = np.log(
                prices / prices.shift(1)
            )

            first_valid_price = valid_prices.iloc[0]

            wealth_index = (
                prices / first_valid_price
            )

            new_df[(ticker, "Adj Close")] = prices
            new_df[(ticker, "Simple Return")] = simple_returns
            new_df[(ticker, "Log Return")] = log_returns
            new_df[(ticker, "Wealth Index")] = wealth_index

            new_df[
                (ticker, "Cumulative Return")
            ] = wealth_index - 1

        return new_df

    def calculate_monthly_summary(
        self,
        df,
        as_percent=False
    ):
        """Calculate monthly return, volatility, and observations."""

        if not isinstance(as_percent, bool):
            raise TypeError(
                "as_percent must be a boolean"
            )

        self._validate_returns_df(
            df,
            ["Simple Return"]
        )

        returns = df.xs(
            key="Simple Return",
            axis=1,
            level=1
        )

        invalid_tickers = returns.columns[
            returns.notna().sum() == 0
        ]

        if not invalid_tickers.empty:
            raise ValueError(
                "No valid Simple Return values for: "
                f"{invalid_tickers.tolist()}"
            )

        monthly = returns.resample("ME")

        monthly_returns = monthly.apply(
            lambda x: (
                (1 + x).prod(min_count=1) - 1
            )
        )

        monthly_volatility = monthly.std(ddof=1)
        monthly_observations = monthly.count()

        monthly_metrics = [
            "Monthly Return",
            "Monthly Volatility",
            "Monthly Observations"
        ]

        summary = pd.DataFrame(
            index=monthly_returns.index,
            columns=pd.MultiIndex.from_product(
                [returns.columns, monthly_metrics],
                names=["Tickers", "Metric"]
            )
        )

        scale = 100 if as_percent else 1

        for ticker in returns.columns:

            summary[
                (ticker, "Monthly Return")
            ] = monthly_returns[ticker] * scale

            summary[
                (ticker, "Monthly Volatility")
            ] = monthly_volatility[ticker] * scale

            summary[
                (ticker, "Monthly Observations")
            ] = monthly_observations[ticker]

        return summary

    def calculate_drawdown_table(
        self,
        df,
        as_percent=False
    ):
        """Calculate running maximum and drawdown for each ticker."""

        if not isinstance(as_percent, bool):
            raise TypeError(
                "as_percent must be a boolean"
            )

        self._validate_returns_df(
            df,
            ["Wealth Index"]
        )

        wealth_index = df.xs(
            key="Wealth Index",
            axis=1,
            level=1
        )

        invalid_tickers = wealth_index.columns[
            wealth_index.notna().sum() == 0
        ]

        if not invalid_tickers.empty:
            raise ValueError(
                "No valid Wealth Index values for: "
                f"{invalid_tickers.tolist()}"
            )

        tickers = wealth_index.columns

        metrics = [
            "Wealth Index",
            "Running Max",
            "Drawdown"
        ]

        drawdown_table = pd.DataFrame(
            index=wealth_index.index,
            columns=pd.MultiIndex.from_product(
                [tickers, metrics],
                names=["Tickers", "Metric"]
            )
        )

        scale = 100 if as_percent else 1

        for ticker in tickers:

            running_max = wealth_index[ticker].cummax()

            drawdown = (
                wealth_index[ticker] / running_max - 1
            )

            drawdown_table[
                (ticker, "Wealth Index")
            ] = wealth_index[ticker]

            drawdown_table[
                (ticker, "Running Max")
            ] = running_max

            drawdown_table[
                (ticker, "Drawdown")
            ] = drawdown * scale

        return drawdown_table

    def summary_drawdown(self, drawdown_table):
        """Return maximum drawdown and its date for each ticker."""

        self._validate_returns_df(
            drawdown_table,
            ["Drawdown"]
        )

        tickers = (
            drawdown_table
            .columns
            .get_level_values(0)
            .unique()
        )

        summary = pd.DataFrame(
            index=tickers,
            columns=[
                "Max Drawdown",
                "Max Drawdown Date"
            ]
        )

        for ticker in tickers:

            drawdown = drawdown_table[
                (ticker, "Drawdown")
            ]

            summary.loc[
                ticker,
                "Max Drawdown"
            ] = drawdown.min()

            summary.loc[
                ticker,
                "Max Drawdown Date"
            ] = drawdown.idxmin()

        summary["Max Drawdown"] = pd.to_numeric(
            summary["Max Drawdown"]
        )

        summary["Max Drawdown Date"] = pd.to_datetime(
            summary["Max Drawdown Date"]
        )

        return summary

    def calculate_performance_metrics(
        self,
        df,
        risk_free=0
    ):
        """Calculate performance and risk metrics for each ticker.

        Args:
            df: DataFrame produced by add_return_columns.
            risk_free: Annual risk-free rate expressed as a decimal.

        Returns:
            DataFrame containing performance metrics by ticker.
        """

        self._validate_returns_df(
            df,
            ["Adj Close", "Simple Return", "Wealth Index"]
        )

        if (
            isinstance(risk_free, bool)
            or not isinstance(risk_free, Real)
        ):
            raise TypeError(
                "risk_free must be a real number"
            )

        if not np.isfinite(risk_free):
            raise ValueError(
                "risk_free must be finite"
            )

        returns = df.loc[
            :,
            pd.IndexSlice[
                :,
                ["Adj Close", "Simple Return"]
            ]
        ]

        tickers = (
            returns
            .columns
            .get_level_values(0)
            .unique()
        )

        for ticker in tickers:

            counts = returns[ticker].count()

            if (counts < 2).any():
                raise ValueError(
                    f"{ticker} must contain at least "
                    "two valid values in both "
                    "'Adj Close' and 'Simple Return'."
                )

        performance_metrics_table = pd.DataFrame(
            index=[
                "Average Daily Return",
                "Annualized Return",
                "Daily Volatility",
                "Annualized Volatility",
                "Sharpe Ratio",
                "Max Drawdown",
                "Max Drawdown Date",
                "Final Cumulative Return",
                "CAGR"
            ],
            columns=tickers
        )

        for ticker in tickers:

            simple_returns = (
                returns[ticker]["Simple Return"]
            )

            average_daily_return = simple_returns.mean()

            annualized_return = (
                average_daily_return * 252
            )

            daily_volatility = simple_returns.std(
                ddof=1
            )

            annualized_volatility = (
                daily_volatility * np.sqrt(252)
            )

            prices = (
                returns[ticker]["Adj Close"]
                .dropna()
            )

            total_growth = (
                prices.iloc[-1] / prices.iloc[0]
            )

            years = (
                prices.index[-1] - prices.index[0]
            ).days / 365.25

            if years <= 0:
                raise ValueError(
                    "Years must be positive"
                )

            cagr = (
                total_growth ** (1 / years) - 1
            )

            if annualized_volatility == 0:
                raise ValueError(
                    f"Annualized volatility cannot "
                    f"be zero for {ticker}"
                )

            performance_metrics_table.loc[
                "Average Daily Return",
                ticker
            ] = average_daily_return

            performance_metrics_table.loc[
                "Annualized Return",
                ticker
            ] = annualized_return

            performance_metrics_table.loc[
                "Daily Volatility",
                ticker
            ] = daily_volatility

            performance_metrics_table.loc[
                "Annualized Volatility",
                ticker
            ] = annualized_volatility

            performance_metrics_table.loc[
                "Sharpe Ratio",
                ticker
            ] = (
                annualized_return - risk_free
            ) / annualized_volatility

            performance_metrics_table.loc[
                "CAGR",
                ticker
            ] = cagr

        drawdown_table = (
            self.calculate_drawdown_table(df)
        )

        drawdown_summary = (
            self.summary_drawdown(drawdown_table)
        )

        for ticker in tickers:

            wealth_index = (
                drawdown_table[ticker]
                ["Wealth Index"]
                .dropna()
            )

            final_cumulative_return = (
                wealth_index.iloc[-1] - 1
            )

            performance_metrics_table.loc[
                "Max Drawdown",
                ticker
            ] = drawdown_summary.loc[
                ticker,
                "Max Drawdown"
            ]

            performance_metrics_table.loc[
                "Max Drawdown Date",
                ticker
            ] = drawdown_summary.loc[
                ticker,
                "Max Drawdown Date"
            ]

            performance_metrics_table.loc[
                "Final Cumulative Return",
                ticker
            ] = final_cumulative_return

        return performance_metrics_table

    def calculate_rolling(
        self,
        df,
        metric,
        period
    ):
        """Calculate rolling average or volatility of daily returns."""

        self._validate_returns_df(
            df,
            ["Simple Return"]
        )

        if not isinstance(metric, str):
            raise TypeError(
                "metric must be a string"
            )

        metric = metric.strip().lower()

        if metric not in ["average", "volatility"]:
            raise ValueError(
                "metric must be either "
                "'average' or 'volatility'"
            )

        if (
            isinstance(period, bool)
            or not isinstance(period, int)
        ):
            raise TypeError(
                "period must be an integer"
            )

        if period < 1:
            raise ValueError(
                "period must be at least 1"
            )

        if metric == "volatility" and period == 1:
            raise ValueError(
                "period must be at least 2 "
                "for volatility"
            )

        returns = df.xs(
            key="Simple Return",
            axis=1,
            level=1
        )

        tickers = returns.columns

        for ticker in tickers:

            valid_count = returns[ticker].count()

            if valid_count < 2:
                raise ValueError(
                    f"{ticker} must contain at least "
                    "two valid return values"
                )

            if period > valid_count:
                raise ValueError(
                    f"Period {period} exceeds the "
                    f"{valid_count} valid return "
                    f"observations for {ticker}"
                )

        name = (
            f"Rolling {metric} (Days={period})"
        )

        rollings = pd.DataFrame(
            index=returns.index,
            columns=pd.MultiIndex.from_product(
                [
                    tickers,
                    [f"Rolling {metric}"]
                ],
                names=["Ticker", "Metric"]
            )
        )

        for ticker in tickers:

            rolling_window = returns[ticker].rolling(
                window=period,
                min_periods=period
            )

            if metric == "average":
                result = rolling_window.mean()

            else:
                result = rolling_window.std(
                    ddof=1
                )

            if not result.notna().any():
                raise ValueError(
                    f"No complete {period}-day rolling "
                    f"window exists for {ticker}"
                )

            rollings[
                (ticker, f"Rolling {metric}")
            ] = result

        rollings.name = name

        return rollings