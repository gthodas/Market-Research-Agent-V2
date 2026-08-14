# import matplotlib.pyplot as plt
# from matplotlib.ticker import FormatStrFormatter
# from . import Calculations_Manager
# from pathlib import Path

# calc = Calculations_Manager.Calculations_Manager()

# class Plot_Manager:


#     def __init__(self,df): #παιρνει clean_df
#         self.returns_df = calc.add_return_columns(df)


#     def plot_wealth_index(self):

#         wealth_index = self.returns_df.xs(key="Wealth Index",axis = 1, level =1)

#         tickers = wealth_index.columns

#         fig, ax = plt.subplots(figsize=(10, 6))

#         for i in tickers:
#             ax.plot(wealth_index.index,wealth_index[i],label =i)

#         ax.set_title("Wealth Index Comparison")
#         ax.set_xlabel("Date")
#         ax.set_ylabel("Wealth Index")
#         ax.grid(True)
#         ax.legend() 
#         ax.tick_params(axis="x", rotation=45)
#         ax.yaxis.set_major_formatter(FormatStrFormatter("%.2f")) 

#         return fig 

#     def plot_drawdown(self):
#         drawdown_table = calc.calculate_drawdown_table(self.returns_df) ####ΠΡΕΠΕΙ ΝΑ ΣΚΕΦΤΕΙΣ ΤΙ Θ ΑΚΑΝΕΙς

#         drawdowns = drawdown_table.xs(key = "Drawdown",axis =1,level =1)

#         tickers = drawdowns.columns

#         fig, ax= plt.subplots(figsize=(10, 6))

#         for i in tickers:
#             ax.plot(drawdowns.index,drawdowns[i],label = i)

#         ax.set_title("Drawdown", fontsize=10)
#         ax.set_xlabel("Date")
#         ax.set_ylabel("Drawdown")
#         ax.grid(True)
#         ax.legend()
#         ax.tick_params(axis="x", rotation=45)
#         ax.yaxis.set_major_formatter(FormatStrFormatter("%.2f"))
              
#         return fig

#     def plot_returns(self):

#         df = self.returns_df

#         returns_table = df.xs(key="Simple Return",axis =1,level =1)

#         tickers = returns_table.columns

#         fig,ax = plt.subplots(figsize=(10, 6))

#         for i in tickers:
#             ax.plot(returns_table.index,returns_table[i],label=i)


#         ax.set_title("Simple Returns", fontsize=10)
#         ax.set_xlabel("Date")
#         ax.set_ylabel("Returns")
#         ax.grid(True)
#         ax.legend()
#         ax.tick_params(axis="x", rotation=45)
#         ax.yaxis.set_major_formatter(FormatStrFormatter("%.2f"))

#         return fig

#     def plot_prices(self):

#         df = self.returns_df

#         prices_table = df.xs(key="Adj Close",axis =1,level =1)

#         tickers = prices_table.columns

#         fig,ax = plt.subplots(figsize=(10, 6))

#         for i in tickers:
#             ax.plot(prices_table.index,prices_table[i],label=i)


#         ax.set_title("Adj Close", fontsize=10)
#         ax.set_xlabel("Date")
#         ax.set_ylabel("Adj Close")
#         ax.grid(True)
#         ax.legend()
#         ax.tick_params(axis="x", rotation=45)
#         ax.yaxis.set_major_formatter(FormatStrFormatter("%.2f"))

#         return fig

#     def plot_monthly_summary(self):
        

#         monthly_summary = calc.calculate_monthly_summary(self.returns_df, as_percent=True)

#         tickers = (
#             monthly_summary.columns
#             .get_level_values("Tickers")
#             .unique()
#         )

#         available_metrics = (
#             monthly_summary.columns
#             .get_level_values("Metric")
#             .unique()
#         )

#         # Υποστηρίζει και τις δύο πιθανές ονομασίες
#         if "Monthly Volatility" in available_metrics:
#             volatility_metric = "Monthly Volatility"
#         elif "Volatility" in available_metrics:
#             volatility_metric = "Volatility"
#         else:
#             raise KeyError(
#                 "Monthly volatility metric does not exist "
#                 "in the monthly summary."
#             )

#         number_of_tickers = len(tickers)

#         if number_of_tickers == 0:
#             raise ValueError("No tickers are available for plotting.")

#         # Μέχρι δύο γραφήματα ανά σειρά
#         number_of_columns = min(2, number_of_tickers)

#         number_of_rows = (
#             number_of_tickers + number_of_columns - 1
#         ) // number_of_columns

#         fig, axes = plt.subplots(
#             nrows=number_of_rows,
#             ncols=number_of_columns,
#             figsize=(
#                 7 * number_of_columns,
#                 4 * number_of_rows
#             ),
#             squeeze=False
#         )

#         axes = axes.flatten()

#         for position, ticker in enumerate(tickers):

#             ax = axes[position]

#             ticker_summary = monthly_summary[ticker]

#             monthly_returns = ticker_summary["Monthly Return"]
#             monthly_volatility = ticker_summary[volatility_metric]

#             x_positions = list(range(len(ticker_summary)))

#             ax.bar(x_positions,monthly_returns,label="Monthly Return")

#             ax.plot(
#                 x_positions,
#                 monthly_volatility,
#                 marker="o",
#                 linewidth=1.5,
#                 label="Monthly Volatility"
#             )

#             month_labels = ticker_summary.index.strftime("%b-%Y")

#             # Αποφεύγει υπερβολικά πολλές ημερομηνίες στον άξονα
#             label_step = max(1, len(month_labels) // 8)

#             visible_positions = x_positions[::label_step]
#             visible_labels = month_labels[::label_step]

#             ax.set_xticks(visible_positions)
#             ax.set_xticklabels(
#                 visible_labels,
#                 rotation=45,
#                 ha="right"
#             )

#             ax.set_title(ticker)
#             ax.set_xlabel("Month")
#             ax.set_ylabel("Percentage (%)")
#             ax.grid(True, axis="y")
#             ax.legend()

#             ax.axhline(
#                 y=0,
#                 linewidth=0.8
#             )

#             ax.yaxis.set_major_formatter(
#                 FormatStrFormatter("%.2f")
#             )

#         # Αφαίρεση κενών subplots όταν ο αριθμός των tickers είναι μονός
#         for position in range(number_of_tickers, len(axes)):
#             axes[position].remove()

#         fig.suptitle(
#             "Monthly Return and Volatility",
#             fontsize=14
#         )

#         fig.tight_layout(rect=[0, 0, 1, 0.96])

#         return fig

    
#     def plot_rolling_summary(self, period):

#         rolling_average = calc.calculate_rolling(
#             self.returns_df,
#             metric="average",
#             period=period
#         )

#         rolling_volatility = calc.calculate_rolling(
#             self.returns_df,
#             metric="volatility",
#             period=period
#         )

#         tickers = tickers = rolling_average.columns.get_level_values(0).unique()
#         number_of_tickers = len(tickers)

#         if number_of_tickers == 0:
#             raise ValueError("No tickers are available for plotting.")

#         number_of_columns = min(2, number_of_tickers)

#         number_of_rows = (
#             number_of_tickers + number_of_columns - 1
#         ) // number_of_columns

#         fig, axes = plt.subplots(
#             nrows=number_of_rows,
#             ncols=number_of_columns,
#             figsize=(
#                 7 * number_of_columns,
#                 4 * number_of_rows
#             ),
#             squeeze=False
#         )

#         axes = axes.flatten()

#         for position, ticker in enumerate(tickers):

#             ax = axes[position]

#             # Μετατροπή από decimal returns σε ποσοστά
#             ticker_average = rolling_average[(ticker, "Rolling average")] * 100

#             ticker_volatility = rolling_volatility[(ticker, "Rolling volatility")] * 100

#             ax.plot(
#                 ticker_average.index,
#                 ticker_average,
#                 label="Rolling Average"
#             )

#             ax.plot(
#                 ticker_volatility.index,
#                 ticker_volatility,
#                 label="Rolling Volatility"
#             )

#             ax.axhline(
#                 y=0,
#                 linewidth=0.8
#             )

#             ax.set_title(f"{ticker} — {period}-Period Rolling Metrics")
#             ax.set_xlabel("Date")
#             ax.set_ylabel("Percentage (%)")
#             ax.grid(True)
#             ax.legend()

#             ax.tick_params(
#                 axis="x",
#                 rotation=45
#             )

#             ax.yaxis.set_major_formatter(
#                 FormatStrFormatter("%.2f")
#             )

#         # Αφαίρεση των κενών subplots
#         for position in range(number_of_tickers, len(axes)):
#             axes[position].remove()


#         fig.suptitle(
#             f"{period}-Period Rolling Average and Volatility",
#             fontsize=14
#         )

#         fig.tight_layout(
#             rect=[0, 0, 1, 0.96]
#         )

#         return fig

#     def save_all_graphs(self,folder_path,period): #Το period ειναι για τα rollings
#         if not isinstance(folder_path, str):
#                 raise TypeError("File path must be a string.")
            
#         if folder_path.strip() == "":
#             raise ValueError("File path cannot be empty.")

#         folder = Path(folder_path) #μετατρεπει το string σε αντικειμενο Path

#         folder.mkdir(parents=True,exist_ok=True) #δημιουργει τον φακελο με αυτην την μεθοδο

#         figures = {
#             "wealth_index.png": self.plot_wealth_index(),
#             "drawdown.png": self.plot_drawdown(),
#             "returns.png": self.plot_returns(),
#             "prices.png": self.plot_prices(),
#             "monthly_summary.png": self.plot_monthly_summary(),
#             "rolling_summary.png": self.plot_rolling_summary(period)}

#         saved_paths = {}

#         for filename, fig in figures.items(): #για καθε Item του dic

#             output_path = folder / filename    #σε καθε επαναληψη το file_path ειναι το folder(αντικεμνο της κλασσης Path)
#                                                 #το filenemai ειναι το key του dictionary
#             fig.savefig(
#                 output_path,
#                 dpi=300,
#                 bbox_inches="tight"
#             )

#             plt.close(fig)

#             saved_paths[filename] = str(output_path)

#         return saved_paths #πχ saved_paths["wealth_index.png"] = "folder/wealth_index.png"

import matplotlib.pyplot as plt
import matplotlib.dates as mdates

from matplotlib.ticker import (
    FormatStrFormatter,
    PercentFormatter
)

from . import Calculations_Manager
from pathlib import Path


calc = Calculations_Manager.Calculations_Manager()


class Plot_Manager:


    def __init__(self, df):  # παίρνει clean_df
        self.returns_df = calc.add_return_columns(df)


    # ============================================================
    # COMMON GRAPH STYLE
    # ============================================================

    def _style_axis(
        self,
        ax,
        title,
        xlabel,
        ylabel,
        grid_axis="both"
    ):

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

        # Αφαιρούμε τα πάνω και δεξιά borders
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        ax.tick_params(
            axis="both",
            labelsize=9
        )

        ax.margins(x=0.01)


    def _format_date_axis(self, ax):

        locator = mdates.AutoDateLocator(
            minticks=4,
            maxticks=8
        )

        formatter = mdates.ConciseDateFormatter(locator)

        ax.xaxis.set_major_locator(locator)
        ax.xaxis.set_major_formatter(formatter)


    # ============================================================
    # WEALTH INDEX
    # ============================================================

    def plot_wealth_index(self):

        wealth_index = self.returns_df.xs(
            key="Wealth Index",
            axis=1,
            level=1
        )

        tickers = wealth_index.columns

        fig, ax = plt.subplots(
            figsize=(11, 6)
        )

        for ticker in tickers:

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


    # ============================================================
    # DRAWDOWN
    # ============================================================

    def plot_drawdown(self):

        drawdown_table = calc.calculate_drawdown_table(
            self.returns_df
        )

        drawdowns = drawdown_table.xs(
            key="Drawdown",
            axis=1,
            level=1
        )

        tickers = drawdowns.columns

        fig, ax = plt.subplots(
            figsize=(11, 6)
        )

        for ticker in tickers:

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

        # -0.20 -> -20%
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


    # ============================================================
    # RETURNS
    # ============================================================

    def plot_returns(self):

        returns_table = self.returns_df.xs(
            key="Simple Return",
            axis=1,
            level=1
        )

        tickers = returns_table.columns

        fig, ax = plt.subplots(
            figsize=(11, 6)
        )

        for ticker in tickers:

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


    # ============================================================
    # PRICES
    # ============================================================

    def plot_prices(self):

        prices_table = self.returns_df.xs(
            key="Adj Close",
            axis=1,
            level=1
        )

        tickers = prices_table.columns

        fig, ax = plt.subplots(
            figsize=(11, 6)
        )

        for ticker in tickers:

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


    # ============================================================
    # MONTHLY SUMMARY
    # ============================================================

    def plot_monthly_summary(self):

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

        if "Monthly Volatility" in available_metrics:

            volatility_metric = "Monthly Volatility"

        elif "Volatility" in available_metrics:

            volatility_metric = "Volatility"

        else:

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
                ticker_summary[volatility_metric]
            )

            x_positions = list(
                range(len(ticker_summary))
            )


            # --------------------------
            # Monthly Returns
            # --------------------------

            ax.bar(
                x_positions,
                monthly_returns,
                label="Monthly Return",
                alpha=0.75
            )


            # --------------------------
            # Monthly Volatility
            # --------------------------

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

            visible_positions = (
                x_positions[::label_step]
            )

            visible_labels = (
                month_labels[::label_step]
            )


            ax.set_xticks(
                visible_positions
            )

            ax.set_xticklabels(
                visible_labels,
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


        # Αφαιρούμε τα κενά graphs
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


    # ============================================================
    # ROLLING SUMMARY
    # ============================================================

    def plot_rolling_summary(self, period):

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


        # Αφαιρούμε τα κενά subplots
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


    # ============================================================
    # SAVE ALL
    # ============================================================

    def save_all_graphs(
        self,
        folder_path,
        period
    ):

        if not isinstance(folder_path, str):

            raise TypeError(
                "File path must be a string."
            )


        if folder_path.strip() == "":

            raise ValueError(
                "File path cannot be empty."
            )


        folder = Path(folder_path)

        folder.mkdir(
            parents=True,
            exist_ok=True
        )


        figures = {

            "wealth_index.png":
                self.plot_wealth_index(),

            "drawdown.png":
                self.plot_drawdown(),

            "returns.png":
                self.plot_returns(),

            "prices.png":
                self.plot_prices(),

            "monthly_summary.png":
                self.plot_monthly_summary(),

            "rolling_summary.png":
                self.plot_rolling_summary(period)

        }


        saved_paths = {}


        for filename, fig in figures.items():

            output_path = folder / filename

            fig.savefig(
                output_path,
                dpi=300,
                bbox_inches="tight"
            )

            plt.close(fig)

            saved_paths[filename] = str(
                output_path
            )


        return saved_paths