# from . import Calculations_Manager
# import pandas as pd

# calc = Calculations_Manager.Calculations_Manager()



# class Export_Manager: 

#     def __init__(self,df):
#         self.returns_df = calc.add_return_columns(df)
        

#     def export_to_excel(self,file_path,period): #παιρνει clean_df
#         if not isinstance(file_path, str):
#                 raise TypeError("File path must be a string.")
            
#         if file_path.strip() == "":
#             raise ValueError("File path cannot be empty.")

#         performance_table = calc.calculate_performance_metrics(self.returns_df)
#         monthly_summary = calc.calculate_monthly_summary(self.returns_df)
#         rolling_average = calc.calculate_rolling(self.returns_df,metric = "average",period = period)
#         rolling_volatility = calc.calculate_rolling(self.returns_df,metric = "volatility",period = period)

#         with pd.ExcelWriter(file_path) as writer:
#              performance_table.to_excel(writer,sheet_name="Performance Metrics",index= False)
#              monthly_summary.to_excel(writer,sheet_name="Monthly Summary")
#              rolling_average.to_excel(writer,sheet_name =f"Rolling Average, P={period}")
#              rolling_volatility.to_excel(writer,sheet_name =f"Rolling Volatility, P={period}")

#         return file_path

from . import Calculations_Manager
import pandas as pd


calc = Calculations_Manager.Calculations_Manager()


class Export_Manager:

    def __init__(self, df):

        self.returns_df = calc.add_return_columns(df)


    def export_to_excel(self, file_path, period):

        # -----------------------------------
        # VALIDATION
        # -----------------------------------

        if not isinstance(file_path, str):
            raise TypeError("File path must be a string.")

        if file_path.strip() == "":
            raise ValueError("File path cannot be empty.")


        # -----------------------------------
        # CALCULATIONS
        # -----------------------------------

        performance_table = calc.calculate_performance_metrics(
            self.returns_df
        )

        monthly_summary = calc.calculate_monthly_summary(
            self.returns_df
        )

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


        # -----------------------------------
        # COPIES ONLY FOR EXCEL
        # -----------------------------------

        performance_table = performance_table.copy()

        monthly_summary = monthly_summary.copy()

        rolling_average = rolling_average.copy()

        rolling_volatility = rolling_volatility.copy()


        # -----------------------------------
        # PERFORMANCE METRICS FORMATTING
        # -----------------------------------

        performance_table.index.name = "Metric"


        # Αφαιρεί το 00:00:00 από ημερομηνίες
        # που βρίσκονται μέσα στα cells
        performance_table = performance_table.map(
            lambda x:
            x.strftime("%Y-%m-%d")
            if isinstance(x, pd.Timestamp)
            else x
        )


        # -----------------------------------
        # DATE INDEX FORMATTING
        # -----------------------------------

        if isinstance(
            monthly_summary.index,
            pd.DatetimeIndex
        ):

            monthly_summary.index = (
                monthly_summary.index.strftime("%Y-%m-%d")
            )


        if isinstance(
            rolling_average.index,
            pd.DatetimeIndex
        ):

            rolling_average.index = (
                rolling_average.index.strftime("%Y-%m-%d")
            )


        if isinstance(
            rolling_volatility.index,
            pd.DatetimeIndex
        ):

            rolling_volatility.index = (
                rolling_volatility.index.strftime("%Y-%m-%d")
            )


        # -----------------------------------
        # CREATE EXCEL FILE
        # -----------------------------------

        with pd.ExcelWriter(
            file_path,
            engine="xlsxwriter"
        ) as writer:


            # -----------------------------------
            # EXPORT TABLES
            # -----------------------------------

            performance_table.to_excel(
                writer,
                sheet_name="Performance Metrics",
                index=True
            )


            monthly_summary.to_excel(
                writer,
                sheet_name="Monthly Summary"
            )


            rolling_average.to_excel(
                writer,
                sheet_name=f"Rolling Average, P={period}"
            )


            rolling_volatility.to_excel(
                writer,
                sheet_name=f"Rolling Volatility, P={period}"
            )


            # -----------------------------------
            # EXCEL FORMATS
            # -----------------------------------

            workbook = writer.book


            # Main dark blue header
            header_format = workbook.add_format({

                "bold": True,

                "font_color": "white",

                "bg_color": "#1F4E78",

                "align": "center",

                "valign": "vcenter",

                "border": 1
            })


            # Light blue second header
            subheader_format = workbook.add_format({

                "bold": True,

                "font_color": "#1F1F1F",

                "bg_color": "#D9EAF7",

                "align": "center",

                "valign": "vcenter",

                "border": 1
            })


            # Numeric cells
            number_format = workbook.add_format({

                "num_format": "0.00",

                "align": "center"
            })


            # -----------------------------------
            # DATAFRAMES BY SHEET
            # -----------------------------------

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


            # -----------------------------------
            # STYLE SHEETS
            # -----------------------------------

            for sheet_name, worksheet in writer.sheets.items():

                df = sheet_data[sheet_name]


                # Πόσες συνολικά στήλες υπάρχουν
                # index + πραγματικές data columns
                total_columns = (
                    len(df.columns)
                    +
                    df.index.nlevels
                )


                # Index της τελευταίας πραγματικής
                # Excel column
                last_column = total_columns - 1


                # --------------------------------
                # GENERAL STYLE
                # --------------------------------

                # Κρύβει τα default gridlines
                worksheet.hide_gridlines(2)


                # Zoom
                worksheet.set_zoom(90)


                # Χρώμα tab
                worksheet.set_tab_color(
                    "#1F4E78"
                )


                # --------------------------------
                # PERFORMANCE METRICS
                # --------------------------------

                if sheet_name == "Performance Metrics":


                    # Metric column
                    worksheet.set_column(
                        0,
                        0,
                        24
                    )


                    # Numeric columns
                    worksheet.set_column(
                        1,
                        last_column,
                        18,
                        number_format
                    )


                    # Μόνο το ύψος της header row
                    worksheet.set_row(
                        0,
                        25
                    )


                    # Dark blue header
                    # ΜΟΝΟ μέχρι την τελευταία
                    # πραγματική στήλη
                    worksheet.conditional_format(
                        0,
                        0,
                        0,
                        last_column,
                        {
                            "type": "formula",

                            "criteria": "=TRUE",

                            "format": header_format
                        }
                    )


                    # Freeze:
                    # header + Metric column
                    worksheet.freeze_panes(
                        1,
                        1
                    )


                # --------------------------------
                # MONTHLY / ROLLING SHEETS
                # --------------------------------

                else:


                    # Date column
                    worksheet.set_column(
                        0,
                        0,
                        14
                    )


                    # Numeric columns
                    worksheet.set_column(
                        1,
                        last_column,
                        18,
                        number_format
                    )


                    # ----------------------------
                    # FIRST HEADER
                    # TICKERS
                    # ----------------------------

                    worksheet.set_row(
                        0,
                        25
                    )


                    worksheet.conditional_format(
                        0,
                        0,
                        0,
                        last_column,
                        {
                            "type": "formula",

                            "criteria": "=TRUE",

                            "format": header_format
                        }
                    )


                    # ----------------------------
                    # SECOND HEADER
                    # METRICS
                    # ----------------------------

                    worksheet.set_row(
                        1,
                        23
                    )


                    worksheet.conditional_format(
                        1,
                        0,
                        1,
                        last_column,
                        {
                            "type": "formula",

                            "criteria": "=TRUE",

                            "format": subheader_format
                        }
                    )


                    # Freeze:
                    # Ticker
                    # Metric
                    # Date
                    # +
                    # Date column
                    worksheet.freeze_panes(
                        3,
                        1
                    )


        return file_path