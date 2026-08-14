import os
import threading
from datetime import datetime as dt
from tkinter import filedialog, messagebox

try:
    import customtkinter as ctk
except ImportError as exc:
    raise ImportError(
        "Mar_V2 requires 'customtkinter'. Install it with: pip install customtkinter"
    ) from exc

from . import Data_Manager
from . import Plot_Manager
from . import Export_Manager


class Mar_V2(ctk.CTk):
    """
    Main GUI for Market Research Agent V2.

    Parameters
    ----------
    catalog : list[str]
        Valid ticker symbols that the user can choose from.
    """

    def __init__(self, catalog):
        super().__init__()

        self.catalog = self._normalize_catalog(catalog)
        self.selected_tickers = []
        self.dm = Data_Manager.Data_Manager()

        self._configure_window()
        self._configure_grid()
        self._build_header()
        self._build_sidebar()
        self._build_main_panel()

        self._refresh_search_results()

    # ------------------------------------------------------------------
    # APP SETUP
    # ------------------------------------------------------------------

    def _normalize_catalog(self, catalog):
        if catalog is None:
            raise ValueError("Ticker catalog cannot be None.")

        try:
            values = list(catalog)
        except TypeError as exc:
            raise TypeError("Ticker catalog must be iterable.") from exc

        cleaned = sorted(
            {
                str(ticker).strip().upper()
                for ticker in values
                if str(ticker).strip()
            }
        )

        if not cleaned:
            raise ValueError("Ticker catalog is empty.")

        return cleaned

    def _configure_window(self):
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        self.title("MAR V2 | Market Research Agent")
        self.geometry("1280x780")
        self.minsize(1100, 700)

        self.configure(fg_color="#070B14")

    def _configure_grid(self):
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

    # ------------------------------------------------------------------
    # HEADER
    # ------------------------------------------------------------------

    def _build_header(self):
        self.header = ctk.CTkFrame(
            self,
            height=86,
            corner_radius=0,
            fg_color="#0B1020"
        )
        self.header.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="nsew"
        )
        self.header.grid_columnconfigure(1, weight=1)

        logo = ctk.CTkLabel(
            self.header,
            text="MAR",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#5EE7FF"
        )
        logo.grid(row=0, column=0, padx=(28, 8), pady=(18, 0), sticky="w")

        version = ctk.CTkLabel(
            self.header,
            text="V2",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#7C8DAA"
        )
        version.grid(row=0, column=1, padx=(0, 0), pady=(27, 0), sticky="w")

        subtitle = ctk.CTkLabel(
            self.header,
            text="MARKET RESEARCH AGENT",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#53627B"
        )
        subtitle.grid(row=1, column=0, columnspan=2, padx=(30, 0), pady=(0, 15), sticky="w")

        self.connection_badge = ctk.CTkLabel(
            self.header,
            text="●  SYSTEM READY",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#5CF2A5"
        )
        self.connection_badge.grid(
            row=0,
            column=2,
            rowspan=2,
            padx=30,
            pady=20,
            sticky="e"
        )

    # ------------------------------------------------------------------
    # SIDEBAR
    # ------------------------------------------------------------------

    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(
            self,
            width=330,
            corner_radius=0,
            fg_color="#0A0F1C"
        )
        self.sidebar.grid(row=1, column=0, sticky="nsew")
        self.sidebar.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(
            self.sidebar,
            text="ANALYSIS SETUP",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#E9F0FF"
        )
        title.grid(row=0, column=0, padx=24, pady=(28, 18), sticky="w")

        self._section_label(self.sidebar, "DATE RANGE", 1)

        self.start_date_entry = ctk.CTkEntry(
            self.sidebar,
            height=42,
            corner_radius=10,
            placeholder_text="Start date  YYYY-MM-DD",
            fg_color="#111827",
            border_color="#22304A"
        )
        self.start_date_entry.grid(row=2, column=0, padx=24, pady=(0, 10), sticky="ew")

        self.end_date_entry = ctk.CTkEntry(
            self.sidebar,
            height=42,
            corner_radius=10,
            placeholder_text="End date  YYYY-MM-DD",
            fg_color="#111827",
            border_color="#22304A"
        )
        self.end_date_entry.grid(row=3, column=0, padx=24, pady=(0, 22), sticky="ew")

        self._section_label(self.sidebar, "ROLLING WINDOW", 4)

        self.period_entry = ctk.CTkEntry(
            self.sidebar,
            height=42,
            corner_radius=10,
            placeholder_text="Period  e.g. 20",
            fg_color="#111827",
            border_color="#22304A"
        )
        self.period_entry.grid(row=5, column=0, padx=24, pady=(0, 22), sticky="ew")

        self._section_label(self.sidebar, "OUTPUT", 6)

        self.excel_path_entry = ctk.CTkEntry(
            self.sidebar,
            height=42,
            corner_radius=10,
            placeholder_text="Excel output path",
            fg_color="#111827",
            border_color="#22304A"
        )
        self.excel_path_entry.grid(row=7, column=0, padx=24, pady=(0, 8), sticky="ew")

        excel_button = ctk.CTkButton(
            self.sidebar,
            text="Choose Excel File",
            height=34,
            corner_radius=8,
            fg_color="#162238",
            hover_color="#203454",
            command=self._choose_excel_path
        )
        excel_button.grid(row=8, column=0, padx=24, pady=(0, 12), sticky="ew")

        self.graphs_path_entry = ctk.CTkEntry(
            self.sidebar,
            height=42,
            corner_radius=10,
            placeholder_text="Graphs output folder",
            fg_color="#111827",
            border_color="#22304A"
        )
        self.graphs_path_entry.grid(row=9, column=0, padx=24, pady=(0, 8), sticky="ew")

        graphs_button = ctk.CTkButton(
            self.sidebar,
            text="Choose Graphs Folder",
            height=34,
            corner_radius=8,
            fg_color="#162238",
            hover_color="#203454",
            command=self._choose_graphs_folder
        )
        graphs_button.grid(row=10, column=0, padx=24, pady=(0, 24), sticky="ew")

        self.run_button = ctk.CTkButton(
            self.sidebar,
            text="RUN ANALYSIS",
            height=48,
            corner_radius=12,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#2D7DFF",
            hover_color="#1766E5",
            command=self._start_analysis
        )
        self.run_button.grid(row=11, column=0, padx=24, pady=(0, 12), sticky="ew")

        self.progress = ctk.CTkProgressBar(
            self.sidebar,
            height=6,
            corner_radius=5,
            mode="indeterminate",
            progress_color="#5EE7FF",
            fg_color="#162238"
        )
        self.progress.grid(row=12, column=0, padx=24, pady=(0, 12), sticky="ew")
        self.progress.set(0)

        self.status_label = ctk.CTkLabel(
            self.sidebar,
            text="Waiting for configuration",
            wraplength=280,
            justify="left",
            font=ctk.CTkFont(size=11),
            text_color="#6F7F99"
        )
        self.status_label.grid(row=13, column=0, padx=24, pady=(0, 24), sticky="w")

    def _section_label(self, parent, text, row):
        label = ctk.CTkLabel(
            parent,
            text=text,
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color="#53627B"
        )
        label.grid(row=row, column=0, padx=24, pady=(0, 8), sticky="w")

    # ------------------------------------------------------------------
    # MAIN PANEL
    # ------------------------------------------------------------------

    def _build_main_panel(self):
        self.main_panel = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color="#070B14"
        )
        self.main_panel.grid(row=1, column=1, sticky="nsew")
        self.main_panel.grid_columnconfigure(0, weight=1)
        self.main_panel.grid_rowconfigure(3, weight=1)

        hero = ctk.CTkLabel(
            self.main_panel,
            text="Build Your Market Universe",
            font=ctk.CTkFont(size=30, weight="bold"),
            text_color="#F4F7FF"
        )
        hero.grid(row=0, column=0, padx=34, pady=(32, 4), sticky="w")

        helper = ctk.CTkLabel(
            self.main_panel,
            text="Search the validated S&P 500 catalog and select the equities to analyze.",
            font=ctk.CTkFont(size=13),
            text_color="#71809B"
        )
        helper.grid(row=1, column=0, padx=34, pady=(0, 22), sticky="w")

        search_card = ctk.CTkFrame(
            self.main_panel,
            corner_radius=16,
            fg_color="#0C1322",
            border_width=1,
            border_color="#17253B"
        )
        search_card.grid(row=2, column=0, padx=34, pady=(0, 18), sticky="ew")
        search_card.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(
            search_card,
            height=50,
            corner_radius=12,
            placeholder_text="Search ticker symbol...",
            font=ctk.CTkFont(size=14),
            fg_color="#101A2B",
            border_color="#263A59"
        )
        self.search_entry.grid(row=0, column=0, padx=(18, 10), pady=18, sticky="ew")
        self.search_entry.bind("<KeyRelease>", self._refresh_search_results)
        self.search_entry.bind("<Return>", self._add_first_search_result)

        self.selected_counter = ctk.CTkLabel(
            search_card,
            text="0 SELECTED",
            width=110,
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#5EE7FF"
        )
        self.selected_counter.grid(row=0, column=1, padx=10, pady=18)

        clear_button = ctk.CTkButton(
            search_card,
            text="Clear",
            width=78,
            height=38,
            corner_radius=10,
            fg_color="#172238",
            hover_color="#263B5D",
            command=self._clear_selected_tickers
        )
        clear_button.grid(row=0, column=2, padx=(0, 18), pady=18)

        content = ctk.CTkFrame(
            self.main_panel,
            corner_radius=0,
            fg_color="transparent"
        )
        content.grid(row=3, column=0, padx=34, pady=(0, 28), sticky="nsew")
        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(1, weight=1)

        results_title = ctk.CTkLabel(
            content,
            text="AVAILABLE TICKERS",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#53627B"
        )
        results_title.grid(row=0, column=0, padx=(0, 10), pady=(0, 8), sticky="w")

        selected_title = ctk.CTkLabel(
            content,
            text="SELECTED UNIVERSE",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#53627B"
        )
        selected_title.grid(row=0, column=1, padx=(10, 0), pady=(0, 8), sticky="w")

        self.results_frame = ctk.CTkScrollableFrame(
            content,
            corner_radius=16,
            fg_color="#0C1322",
            border_width=1,
            border_color="#17253B"
        )
        self.results_frame.grid(
            row=1,
            column=0,
            padx=(0, 10),
            sticky="nsew"
        )
        self.results_frame.grid_columnconfigure(0, weight=1)

        self.selected_frame = ctk.CTkScrollableFrame(
            content,
            corner_radius=16,
            fg_color="#0C1322",
            border_width=1,
            border_color="#17253B"
        )
        self.selected_frame.grid(
            row=1,
            column=1,
            padx=(10, 0),
            sticky="nsew"
        )
        self.selected_frame.grid_columnconfigure(0, weight=1)

    # ------------------------------------------------------------------
    # TICKER SEARCH / SELECTION
    # ------------------------------------------------------------------

    def _refresh_search_results(self, event=None):
        for widget in self.results_frame.winfo_children():
            widget.destroy()

        query = self.search_entry.get().strip().upper() if hasattr(self, "search_entry") else ""

        if query:
            matches = [
                ticker for ticker in self.catalog
                if query in ticker and ticker not in self.selected_tickers
            ]
        else:
            matches = [
                ticker for ticker in self.catalog
                if ticker not in self.selected_tickers
            ]

        matches = matches[:50]

        if not matches:
            empty_label = ctk.CTkLabel(
                self.results_frame,
                text="No matching tickers",
                text_color="#66758E"
            )
            empty_label.grid(row=0, column=0, padx=16, pady=18, sticky="w")
            return

        for row, ticker in enumerate(matches):
            button = ctk.CTkButton(
                self.results_frame,
                text=f"+   {ticker}",
                height=38,
                anchor="w",
                corner_radius=9,
                fg_color="#111A2B",
                hover_color="#19304B",
                text_color="#DCE8FF",
                command=lambda t=ticker: self._add_ticker(t)
            )
            button.grid(
                row=row,
                column=0,
                padx=8,
                pady=4,
                sticky="ew"
            )

    def _add_first_search_result(self, event=None):
        query = self.search_entry.get().strip().upper()

        if not query:
            return

        exact = [
            ticker for ticker in self.catalog
            if ticker == query and ticker not in self.selected_tickers
        ]

        if exact:
            self._add_ticker(exact[0])
            return

        partial = [
            ticker for ticker in self.catalog
            if query in ticker and ticker not in self.selected_tickers
        ]

        if partial:
            self._add_ticker(partial[0])

    def _add_ticker(self, ticker):
        if ticker not in self.selected_tickers:
            self.selected_tickers.append(ticker)
            self.selected_tickers.sort()

        self.search_entry.delete(0, "end")
        self._refresh_search_results()
        self._refresh_selected_tickers()

    def _remove_ticker(self, ticker):
        if ticker in self.selected_tickers:
            self.selected_tickers.remove(ticker)

        self._refresh_search_results()
        self._refresh_selected_tickers()

    def _clear_selected_tickers(self):
        self.selected_tickers.clear()
        self._refresh_search_results()
        self._refresh_selected_tickers()

    def _refresh_selected_tickers(self):
        for widget in self.selected_frame.winfo_children():
            widget.destroy()

        self.selected_counter.configure(
            text=f"{len(self.selected_tickers)} SELECTED"
        )

        if not self.selected_tickers:
            empty_label = ctk.CTkLabel(
                self.selected_frame,
                text="Your selected tickers will appear here.",
                wraplength=300,
                justify="left",
                text_color="#66758E"
            )
            empty_label.grid(row=0, column=0, padx=16, pady=18, sticky="w")
            return

        for row, ticker in enumerate(self.selected_tickers):
            ticker_card = ctk.CTkFrame(
                self.selected_frame,
                height=44,
                corner_radius=10,
                fg_color="#101B2E"
            )
            ticker_card.grid(
                row=row,
                column=0,
                padx=8,
                pady=5,
                sticky="ew"
            )
            ticker_card.grid_columnconfigure(0, weight=1)

            label = ctk.CTkLabel(
                ticker_card,
                text=ticker,
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color="#F0F5FF"
            )
            label.grid(row=0, column=0, padx=14, pady=10, sticky="w")

            remove_button = ctk.CTkButton(
                ticker_card,
                text="×",
                width=32,
                height=30,
                corner_radius=8,
                fg_color="#17253B",
                hover_color="#7A2633",
                command=lambda t=ticker: self._remove_ticker(t)
            )
            remove_button.grid(row=0, column=1, padx=8, pady=6)

    # ------------------------------------------------------------------
    # FILE / FOLDER PICKERS
    # ------------------------------------------------------------------

    def _choose_excel_path(self):
        file_path = filedialog.asksaveasfilename(
            title="Choose Excel output",
            defaultextension=".xlsx",
            filetypes=[("Excel workbook", "*.xlsx")]
        )

        if file_path:
            self.excel_path_entry.delete(0, "end")
            self.excel_path_entry.insert(0, file_path)

    def _choose_graphs_folder(self):
        folder = filedialog.askdirectory(
            title="Choose graphs output folder"
        )

        if folder:
            self.graphs_path_entry.delete(0, "end")
            self.graphs_path_entry.insert(0, folder)

    # ------------------------------------------------------------------
    # ANALYSIS
    # ------------------------------------------------------------------

    def _read_inputs(self):
        if not self.selected_tickers:
            raise ValueError("Select at least one ticker.")

        start_date = self.start_date_entry.get().strip()
        end_date = self.end_date_entry.get().strip()

        try:
            start_dt = dt.strptime(start_date, "%Y-%m-%d")
            end_dt = dt.strptime(end_date, "%Y-%m-%d")
        except ValueError as exc:
            raise ValueError(
                "Dates must use the format YYYY-MM-DD."
            ) from exc

        if start_dt >= end_dt:
            raise ValueError("Start date must be earlier than end date.")

        period_text = self.period_entry.get().strip()

        try:
            period = int(period_text)
        except ValueError as exc:
            raise ValueError("Rolling period must be an integer.") from exc

        if period < 1:
            raise ValueError("Rolling period must be at least 1.")

        excel_path = self.excel_path_entry.get().strip()
        graphs_folder = self.graphs_path_entry.get().strip()

        if not excel_path:
            raise ValueError("Choose an Excel output path.")

        if not graphs_folder:
            raise ValueError("Choose a graphs output folder.")

        if not excel_path.lower().endswith(".xlsx"):
            excel_path += ".xlsx"

        return {
            "tickers": self.selected_tickers.copy(),
            "start_date": start_date,
            "end_date": end_date,
            "period": period,
            "excel_path": excel_path,
            "graphs_folder": graphs_folder
        }

    def _start_analysis(self):
        try:
            inputs = self._read_inputs()
        except Exception as exc:
            messagebox.showerror("Invalid configuration", str(exc))
            return

        self._set_busy_state(True, "Downloading market data...")

        worker = threading.Thread(
            target=self._run_analysis_worker,
            args=(inputs,),
            daemon=True
        )
        worker.start()

    def _run_analysis_worker(self, inputs):
        try:
            excel_path = inputs["excel_path"]
            graphs_folder = inputs["graphs_folder"]

            excel_parent = os.path.dirname(excel_path)
            if excel_parent:
                os.makedirs(excel_parent, exist_ok=True)

            os.makedirs(graphs_folder, exist_ok=True)

            raw_data = self.dm.download_data_from_yf(
                inputs["tickers"],
                inputs["start_date"],
                inputs["end_date"]
            )

            self.after(
                0,
                lambda: self.status_label.configure(
                    text="Cleaning downloaded data..."
                )
            )

            clean_data = self.dm.clean_df(raw_data)

            self.after(
                0,
                lambda: self.status_label.configure(
                    text="Generating Excel analytics..."
                )
            )

            exporter = Export_Manager.Export_Manager(clean_data)
            exporter.export_to_excel(
                excel_path,
                inputs["period"]
            )

            self.after(
                0,
                lambda: self.status_label.configure(
                    text="Rendering and saving graphs..."
                )
            )

            plotter = Plot_Manager.Plot_Manager(clean_data)
            plotter.save_all_graphs(
                graphs_folder,
                inputs["period"]
            )

            self.after(
                0,
                lambda: self._analysis_finished(
                    excel_path,
                    graphs_folder
                )
            )

        except Exception as exc:
            self.after(
                0,
                lambda e=exc: self._analysis_failed(e)
            )

    def _set_busy_state(self, busy, status_text):
        if busy:
            self.run_button.configure(
                state="disabled",
                text="PROCESSING..."
            )
            self.progress.start()
            self.connection_badge.configure(
                text="●  ANALYSIS ACTIVE",
                text_color="#5EE7FF"
            )
        else:
            self.run_button.configure(
                state="normal",
                text="RUN ANALYSIS"
            )
            self.progress.stop()
            self.progress.set(0)
            self.connection_badge.configure(
                text="●  SYSTEM READY",
                text_color="#5CF2A5"
            )

        self.status_label.configure(text=status_text)

    def _analysis_finished(self, excel_path, graphs_folder):
        self._set_busy_state(
            False,
            "Analysis completed successfully."
        )

        messagebox.showinfo(
            "Analysis complete",
            "Market analysis completed successfully.\n\n"
            f"Excel:\n{excel_path}\n\n"
            f"Graphs:\n{graphs_folder}"
        )

    def _analysis_failed(self, error):
        self._set_busy_state(
            False,
            f"Analysis failed: {error}"
        )

        messagebox.showerror(
            "Analysis failed",
            str(error)
        )

    # ------------------------------------------------------------------
    # PUBLIC ENTRY POINT
    # ------------------------------------------------------------------

    def run(self):
        self.mainloop()
