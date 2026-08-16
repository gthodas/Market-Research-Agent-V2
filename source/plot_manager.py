"""Create and export financial charts for the Market Research Agent."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.dates as mdates

from matplotlib.ticker import (
    FormatStrFormatter,
    PercentFormatter
)

from . import calculations_manager


calc = calculations_manager.Calculations_Manager()


class Plot_Manager:
    """Create financial charts from cleaned adjusted-close data."""

    def __init__(self, df):
        self.returns_df = calc.add_return_columns(df)

    def _style_axis(
        self,
        ax,
        title,
        xlabel,
        ylabel,
        grid_axis="both"
    ):
        """Apply the common visual style used by application charts."""

        ax.set_title(
            title,
            fontsize=13,
            fontweight="bold",
            pad=12
        )

        ax.set_xlabel(
            xlabel,
            fontsize=10
        )

        ax.set_ylabel(
            ylabel,
            fontsize=10
        )

        ax.grid(
            True,
            axis=grid_axis,
            alpha=0.25,
            linewidth=0.8
        )

        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        ax.tick_params(
            axis="both",
            labelsize=9
        )

        ax.margins(x=0.01)

    def _format_date_axis(self, ax):
        """Apply automatic concise date formatting to an x-axis."""

        locator = mdates.AutoDateLocator(
            minticks=4,
            maxticks=8
        )

        formatter = mdates.ConciseDateFormatter(
            locator
        )

        ax.xaxis.set_major_locator(locator)
        ax.xaxis.set_major_formatter(formatter)

    def plot_wealth_index(self):
        """Plot the wealth index for all selected tickers."""

        wealth_index = self.returns_df.xs(
            key="Wealth Index",
            axis=1,
            level=1
        )

        fig, ax = plt.subplots(
            figsize=(11, 6)
        )

        for ticker in wealth_index.columns:
            ax.plot(
                wealth_index.index,
                wealth_index[ticker],
                label=ticker,
                linewidth=2
            )

        self._style_axis(
            ax=ax,
            title="Wealth Index Comparison",
            xlabel="Date",
            ylabel="Wealth Index"
        )

        self._format_date_axis(ax)

        ax.yaxis.set_major_formatter(
            FormatStrFormatter("%.2f")
        )

        ax.legend(
            title="Ticker",
            frameon=False
        )

        fig.tight_layout()

        return fig

    def plot_drawdown(self):
        """Plot drawdown through time for all selected tickers."""

        drawdown_table = calc.calculate_drawdown_table(
            self.returns_df
        )

        drawdowns = drawdown_table.xs(
            key="Drawdown",
            axis=1,
            level=1
        )

        fig, ax = plt.subplots(
            figsize=(11, 6)
        )

        for ticker in drawdowns.columns:
            ax.plot(
                drawdowns.index,
                drawdowns[ticker],
                label=ticker,
                linewidth=1.8
            )

        ax.axhline(
            y=0,
            linewidth=1,
            alpha=0.7
        )

        self._style_axis(
            ax=ax,
            title="Portfolio Drawdown",
            xlabel="Date",
            ylabel="Drawdown"
        )

        self._format_date_axis(ax)

        ax.yaxis.set_major_formatter(
            PercentFormatter(
                xmax=1,
                decimals=1
            )
        )

        ax.legend(
            title="Ticker",
            frameon=False
        )

        fig.tight_layout()

        return fig

    def plot_returns(self):
        """Plot daily simple returns for all selected tickers."""

        returns_table = self.returns_df.xs(
            key="Simple Return",
            axis=1,
            level=1
        )

        fig, ax = plt.subplots(
            figsize=(11, 6)
        )

        for ticker in returns_table.columns:
            ax.plot(
                returns_table.index,
                returns_table[ticker],
                label=ticker,
                linewidth=1,
                alpha=0.8
            )

        ax.axhline(
            y=0,
            linewidth=1,
            alpha=0.7
        )

        self._style_axis(
            ax=ax,
            title="Daily Returns",
            xlabel="Date",
            ylabel="Return"
        )

        self._format_date_axis(ax)

        ax.yaxis.set_major_formatter(
            PercentFormatter(
                xmax=1,
                decimals=1
            )
        )

        ax.legend(
            title="Ticker",
            frameon=False
        )

        fig.tight_layout()

        return fig

    def plot_prices(self):
        """Plot adjusted closing prices for all selected tickers."""

        prices_table = self.returns_df.xs(
            key="Adj Close",
            axis=1,
            level=1
        )

        fig, ax = plt.subplots(
            figsize=(11, 6)
        )

        for ticker in prices_table.columns:
            ax.plot(
                prices_table.index,
                prices_table[ticker],
                label=ticker,
                linewidth=2
            )

        self._style_axis(
            ax=ax,
            title="Adjusted Closing Prices",
            xlabel="Date",
            ylabel="Price"
        )

        self._format_date_axis(ax)

        ax.yaxis.set_major_formatter(
            FormatStrFormatter("%.2f")
        )

        ax.legend(
            title="Ticker",
            frameon=False
        )

        fig.tight_layout()

        return fig

    def plot_monthly_summary(self):
        """Plot monthly return and volatility for each ticker."""

        monthly_summary = calc.calculate_monthly_summary(
            self.returns_df,
            as_percent=True
        )

        tickers = (
            monthly_summary.columns
            .get_level_values("Tickers")
            .unique()
        )

        available_metrics = (
            monthly_summary.columns
            .get_level_values("Metric")
            .unique()
        )

        if "Monthly Volatility" not in available_metrics:
            raise KeyError(
                "Monthly volatility metric does not exist "
                "in the monthly summary."
            )

        number_of_tickers = len(tickers)

        if number_of_tickers == 0:
            raise ValueError(
                "No tickers are available for plotting."
            )

        number_of_columns = min(
            2,
            number_of_tickers
        )

        number_of_rows = (
            number_of_tickers
            + number_of_columns
            - 1
        ) // number_of_columns

        fig, axes = plt.subplots(
            nrows=number_of_rows,
            ncols=number_of_columns,
            figsize=(
                7 * number_of_columns,
                4.5 * number_of_rows
            ),
            squeeze=False
        )

        axes = axes.flatten()

        for position, ticker in enumerate(tickers):

            ax = axes[position]
            ticker_summary = monthly_summary[ticker]

            monthly_returns = (
                ticker_summary["Monthly Return"]
            )

            monthly_volatility = (
                ticker_summary["Monthly Volatility"]
            )

            x_positions = list(
                range(len(ticker_summary))
            )

            ax.bar(
                x_positions,
                monthly_returns,
                label="Monthly Return",
                alpha=0.75
            )

            ax.plot(
                x_positions,
                monthly_volatility,
                marker="o",
                markersize=4,
                linewidth=1.8,
                color="orange",
                label="Monthly Volatility"
            )

            month_labels = (
                ticker_summary.index
                .strftime("%b-%Y")
            )

            label_step = max(
                1,
                len(month_labels) // 8
            )

            ax.set_xticks(
                x_positions[::label_step]
            )

            ax.set_xticklabels(
                month_labels[::label_step],
                rotation=45,
                ha="right"
            )

            ax.axhline(
                y=0,
                linewidth=1,
                alpha=0.7
            )

            self._style_axis(
                ax=ax,
                title=ticker,
                xlabel="Month",
                ylabel="Percentage (%)",
                grid_axis="y"
            )

            ax.legend(
                frameon=False,
                fontsize=9
            )

            ax.yaxis.set_major_formatter(
                FormatStrFormatter("%.2f")
            )

        for position in range(
            number_of_tickers,
            len(axes)
        ):
            axes[position].remove()

        fig.suptitle(
            "Monthly Return and Volatility",
            fontsize=16,
            fontweight="bold",
            y=1
        )

        fig.tight_layout()

        return fig

    def plot_rolling_summary(self, period):
        """Plot rolling average return and volatility for each ticker."""

        rolling_average = calc.calculate_rolling(
            self.returns_df,
            metric="average",
            period=period
        )

        rolling_volatility = calc.calculate_rolling(
            self.returns_df,
            metric="volatility",
            period=period
        )

        tickers = (
            rolling_average.columns
            .get_level_values(0)
            .unique()
        )

        number_of_tickers = len(tickers)

        if number_of_tickers == 0:
            raise ValueError(
                "No tickers are available for plotting."
            )

        number_of_columns = min(
            2,
            number_of_tickers
        )

        number_of_rows = (
            number_of_tickers
            + number_of_columns
            - 1
        ) // number_of_columns

        fig, axes = plt.subplots(
            nrows=number_of_rows,
            ncols=number_of_columns,
            figsize=(
                7 * number_of_columns,
                4.5 * number_of_rows
            ),
            squeeze=False
        )

        axes = axes.flatten()

        for position, ticker in enumerate(tickers):

            ax = axes[position]

            ticker_average = (
                rolling_average[
                    (ticker, "Rolling average")
                ]
                * 100
            )

            ticker_volatility = (
                rolling_volatility[
                    (ticker, "Rolling volatility")
                ]
                * 100
            )

            ax.plot(
                ticker_average.index,
                ticker_average,
                label="Rolling Average",
                linewidth=1.8
            )

            ax.plot(
                ticker_volatility.index,
                ticker_volatility,
                label="Rolling Volatility",
                linewidth=1.8
            )

            ax.axhline(
                y=0,
                linewidth=1,
                alpha=0.7
            )

            self._style_axis(
                ax=ax,
                title=f"{ticker} — {period}-Period",
                xlabel="Date",
                ylabel="Percentage (%)"
            )

            self._format_date_axis(ax)

            ax.legend(
                frameon=False,
                fontsize=9
            )

            ax.yaxis.set_major_formatter(
                FormatStrFormatter("%.2f")
            )

        for position in range(
            number_of_tickers,
            len(axes)
        ):
            axes[position].remove()

        fig.suptitle(
            f"{period}-Period Rolling Average and Volatility",
            fontsize=16,
            fontweight="bold",
            y=1
        )

        fig.tight_layout()

        return fig

    def save_all_graphs(
        self,
        folder_path,
        period
    ):
        """Create and save all application charts to a folder."""

        if not isinstance(folder_path, str):
            raise TypeError(
                "File path must be a string."
            )

        if not folder_path.strip():
            raise ValueError(
                "File path cannot be empty."
            )

        folder = Path(folder_path)

        folder.mkdir(
            parents=True,
            exist_ok=True
        )

        plot_functions = {
            "wealth_index.png": self.plot_wealth_index,
            "drawdown.png": self.plot_drawdown,
            "returns.png": self.plot_returns,
            "prices.png": self.plot_prices,
            "monthly_summary.png": self.plot_monthly_summary,
            "rolling_summary.png":
                lambda: self.plot_rolling_summary(period)
        }

        saved_paths = {}

        for filename, plot_function in plot_functions.items():

            fig = plot_function()

            output_path = folder / filename

            try:
                fig.savefig(
                    output_path,
                    dpi=300,
                    bbox_inches="tight"
                )

                saved_paths[filename] = str(
                    output_path
                )

            finally:
                plt.close(fig)

        return saved_paths