"""Export financial analytics to a formatted Excel workbook."""

import pandas as pd

from . import calculations_manager


calc = calculations_manager.Calculations_Manager()


class Export_Manager:
    """Export calculated market analytics to Excel."""

    def __init__(self, df):
        self.returns_df = calc.add_return_columns(df)

    def export_to_excel(
        self,
        file_path: str,
        period: int
    ) -> str:
        """Export performance, monthly, and rolling metrics to Excel."""

        if not isinstance(file_path, str):
            raise TypeError(
                "File path must be a string."
            )

        file_path = file_path.strip()

        if not file_path:
            raise ValueError(
                "File path cannot be empty."
            )

        # ------------------------------------------------------
        # CALCULATIONS
        # ------------------------------------------------------

        performance_table = (
            calc.calculate_performance_metrics(
                self.returns_df
            )
            .copy()
        )

        monthly_summary = (
            calc.calculate_monthly_summary(
                self.returns_df
            )
            .copy()
        )

        rolling_average = (
            calc.calculate_rolling(
                self.returns_df,
                metric="average",
                period=period
            )
            .copy()
        )

        rolling_volatility = (
            calc.calculate_rolling(
                self.returns_df,
                metric="volatility",
                period=period
            )
            .copy()
        )

        # ------------------------------------------------------
        # PREPARE DATA FOR EXCEL
        # ------------------------------------------------------

        performance_table.index.name = "Metric"

        performance_table.loc[
            "Max Drawdown Date"
        ] = performance_table.loc[
            "Max Drawdown Date"
        ].apply(
            lambda value:
                value.strftime("%Y-%m-%d")
                if isinstance(value, pd.Timestamp)
                else value
        )

        for dataframe in (
            monthly_summary,
            rolling_average,
            rolling_volatility
        ):
            if isinstance(
                dataframe.index,
                pd.DatetimeIndex
            ):
                dataframe.index = (
                    dataframe.index.strftime(
                        "%Y-%m-%d"
                    )
                )

        sheet_data = {
            "Performance Metrics":
                performance_table,

            "Monthly Summary":
                monthly_summary,

            f"Rolling Average, P={period}":
                rolling_average,

            f"Rolling Volatility, P={period}":
                rolling_volatility
        }

        # ------------------------------------------------------
        # CREATE EXCEL FILE
        # ------------------------------------------------------

        with pd.ExcelWriter(
            file_path,
            engine="xlsxwriter"
        ) as writer:

            for (
                sheet_name,
                dataframe
            ) in sheet_data.items():

                dataframe.to_excel(
                    writer,
                    sheet_name=sheet_name,
                    index=True
                )

            workbook = writer.book

            formats = self._create_formats(
                workbook
            )

            self._format_performance_sheet(
                worksheet=writer.sheets[
                    "Performance Metrics"
                ],
                dataframe=performance_table,
                formats=formats
            )

            self._format_multiindex_sheet(
                worksheet=writer.sheets[
                    "Monthly Summary"
                ],
                dataframe=monthly_summary,
                formats=formats
            )

            self._format_multiindex_sheet(
                worksheet=writer.sheets[
                    f"Rolling Average, P={period}"
                ],
                dataframe=rolling_average,
                formats=formats
            )

            self._format_multiindex_sheet(
                worksheet=writer.sheets[
                    f"Rolling Volatility, P={period}"
                ],
                dataframe=rolling_volatility,
                formats=formats
            )

        return file_path

    @staticmethod
    def _create_formats(workbook):
        """Create reusable Excel cell formats."""

        header_format = workbook.add_format({
            "bold": True,
            "font_color": "white",
            "bg_color": "#1F4E78",
            "align": "center",
            "valign": "vcenter",
            "border": 1
        })

        subheader_format = workbook.add_format({
            "bold": True,
            "font_color": "#1F1F1F",
            "bg_color": "#D9EAF7",
            "align": "center",
            "valign": "vcenter",
            "border": 1
        })

        metric_format = workbook.add_format({
            "bold": True,
            "font_color": "#1F1F1F",
            "bg_color": "#EAF2F8",
            "align": "left",
            "valign": "vcenter",
            "border": 1
        })

        percentage_format = workbook.add_format({
            "num_format": "0.00%",
            "align": "center",
            "valign": "vcenter",
            "border": 1
        })

        number_format = workbook.add_format({
            "num_format": "0.00",
            "align": "center",
            "valign": "vcenter",
            "border": 1
        })

        integer_format = workbook.add_format({
            "num_format": "0",
            "align": "center",
            "valign": "vcenter",
            "border": 1
        })

        date_format = workbook.add_format({
            "align": "center",
            "valign": "vcenter",
            "border": 1
        })

        negative_format = workbook.add_format({
            "font_color": "#C00000"
        })

        return {
            "header":
                header_format,

            "subheader":
                subheader_format,

            "metric":
                metric_format,

            "percentage":
                percentage_format,

            "number":
                number_format,

            "integer":
                integer_format,

            "date":
                date_format,

            "negative":
                negative_format
        }

    @staticmethod
    def _apply_general_sheet_style(
        worksheet
    ):
        """Apply common workbook styling."""

        worksheet.hide_gridlines(2)

        worksheet.set_zoom(90)

        worksheet.set_tab_color(
            "#1F4E78"
        )

        worksheet.set_default_row(
            21
        )

    def _format_performance_sheet(
        self,
        worksheet,
        dataframe,
        formats
    ):
        """Format the Performance Metrics worksheet."""

        self._apply_general_sheet_style(
            worksheet
        )

        last_column = len(
            dataframe.columns
        )

        # Metric labels
        worksheet.set_column(
            0,
            0,
            27
        )

        # Ticker columns
        worksheet.set_column(
            1,
            last_column,
            18
        )

        # Header row
        worksheet.set_row(
            0,
            27
        )

        worksheet.conditional_format(
            0,
            0,
            0,
            last_column,
            {
                "type": "formula",
                "criteria": "=TRUE",
                "format": formats["header"]
            }
        )

        percentage_metrics = {
            "Average Daily Return",
            "Annualized Return",
            "Daily Volatility",
            "Annualized Volatility",
            "Max Drawdown",
            "Final Cumulative Return",
            "CAGR"
        }

        for (
            excel_row,
            metric
        ) in enumerate(
            dataframe.index,
            start=1
        ):

            worksheet.set_row(
                excel_row,
                22
            )

            # Rewrite metric name with consistent formatting
            worksheet.write(
                excel_row,
                0,
                metric,
                formats["metric"]
            )

            if metric in percentage_metrics:

                cell_format = (
                    formats["percentage"]
                )

            elif metric == "Sharpe Ratio":

                cell_format = (
                    formats["number"]
                )

            elif metric == "Max Drawdown Date":

                cell_format = (
                    formats["date"]
                )

            else:

                cell_format = (
                    formats["number"]
                )

            for (
                dataframe_column,
                ticker
            ) in enumerate(
                dataframe.columns
            ):

                excel_column = (
                    dataframe_column + 1
                )

                value = dataframe.loc[
                    metric,
                    ticker
                ]

                if pd.isna(value):

                    worksheet.write_blank(
                        excel_row,
                        excel_column,
                        None,
                        cell_format
                    )

                elif isinstance(
                    value,
                    (int, float)
                ):

                    worksheet.write_number(
                        excel_row,
                        excel_column,
                        float(value),
                        cell_format
                    )

                else:

                    worksheet.write(
                        excel_row,
                        excel_column,
                        value,
                        cell_format
                    )

        # Red font for negative numeric values
        worksheet.conditional_format(
            1,
            1,
            len(dataframe.index),
            last_column,
            {
                "type": "cell",
                "criteria": "<",
                "value": 0,
                "format": formats["negative"]
            }
        )

        # Keep headers and metric column visible
        worksheet.freeze_panes(
            1,
            1
        )

    def _format_multiindex_sheet(
        self,
        worksheet,
        dataframe,
        formats
    ):
        """Format monthly and rolling worksheets."""

        self._apply_general_sheet_style(
            worksheet
        )

        total_columns = (
            len(dataframe.columns)
            + dataframe.index.nlevels
        )

        last_column = (
            total_columns - 1
        )

        # Date/index column
        worksheet.set_column(
            0,
            0,
            14,
            formats["date"]
        )

        # Main ticker header
        worksheet.set_row(
            0,
            27
        )

        worksheet.conditional_format(
            0,
            0,
            0,
            last_column,
            {
                "type": "formula",
                "criteria": "=TRUE",
                "format": formats["header"]
            }
        )

        # Metric header
        worksheet.set_row(
            1,
            24
        )

        worksheet.conditional_format(
            1,
            0,
            1,
            last_column,
            {
                "type": "formula",
                "criteria": "=TRUE",
                "format": formats["subheader"]
            }
        )

        # Pandas MultiIndex export leaves another
        # row before the actual data starts.
        first_data_row = 3

        for (
            excel_column,
            column
        ) in enumerate(
            dataframe.columns,
            start=dataframe.index.nlevels
        ):

            if isinstance(
                column,
                tuple
            ):
                metric = column[1]

            else:
                metric = str(
                    column
                )

            if (
                metric
                == "Monthly Observations"
            ):

                cell_format = (
                    formats["integer"]
                )

            else:

                cell_format = (
                    formats["percentage"]
                )

            worksheet.set_column(
                excel_column,
                excel_column,
                19,
                cell_format
            )

        last_data_row = (
            first_data_row
            + len(dataframe)
            - 1
        )

        if len(dataframe) > 0:

            worksheet.conditional_format(
                first_data_row,
                1,
                last_data_row,
                last_column,
                {
                    "type": "cell",
                    "criteria": "<",
                    "value": 0,
                    "format": formats["negative"]
                }
            )

        # Keep ticker/metric headers and dates visible
        worksheet.freeze_panes(
            3,
            1
        )