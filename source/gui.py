"""Graphical interface for the Market Research Agent."""

import calendar
import os
import threading
from datetime import datetime as dt
from datetime import timedelta
from tkinter import filedialog, messagebox

try:
    import customtkinter as ctk

except ImportError as exc:
    raise ImportError(
        "Market Research Agent requires customtkinter. "
        "Install it with: pip install customtkinter"
    ) from exc

from . import data_manager
from . import export_manager
from . import plot_manager


class Mar_V2(ctk.CTk):
    """Main graphical interface for Market Research Agent V2."""

    BACKGROUND = "#050914"
    PANEL = "#080E1B"
    CARD = "#0D1627"
    CARD_LIGHT = "#111D31"

    BORDER = "#1B2A43"

    TEXT_PRIMARY = "#F4F7FF"
    TEXT_SECONDARY = "#7E8DA8"
    TEXT_MUTED = "#52617A"

    BLUE = "#327DFF"
    CYAN = "#58E6FF"
    GREEN = "#5CF2A5"

    def __init__(self, catalog):
        super().__init__()

        self.catalog = self._normalize_catalog(
            catalog
        )

        self.selected_tickers = []

        self.dm = data_manager.Data_Manager()

        self._configure_window()
        self._configure_grid()

        self._build_header()
        self._build_sidebar()
        self._build_main_panel()

        self._refresh_search_results()
        self._refresh_selected_tickers()

    # ==========================================================
    # APPLICATION SETUP
    # ==========================================================

    def _normalize_catalog(self, catalog):

        if catalog is None:
            raise ValueError(
                "Ticker catalog cannot be None."
            )

        try:
            values = list(catalog)

        except TypeError as exc:
            raise TypeError(
                "Ticker catalog must be iterable."
            ) from exc

        normalized = {}

        for item in values:

            if isinstance(item, dict):

                symbol = str(
                    item.get("symbol", "")
                ).strip().upper()

                company = str(
                    item.get("company", "")
                ).strip()

            else:

                symbol = str(
                    item
                ).strip().upper()

                company = ""

            if not symbol:
                continue

            normalized[symbol] = {
                "symbol": symbol,
                "company": company
            }

        if not normalized:
            raise ValueError(
                "Ticker catalog is empty."
            )

        return sorted(
            normalized.values(),
            key=lambda item: item["symbol"]
        )

    def _configure_window(self):

        ctk.set_appearance_mode(
            "dark"
        )

        ctk.set_default_color_theme(
            "dark-blue"
        )

        self.title(
            "MAR V2 | Market Research Agent"
        )

        self.geometry(
            "1380x820"
        )

        self.minsize(
            1180,
            720
        )

        self.configure(
            fg_color=self.BACKGROUND
        )

    def _configure_grid(self):

        self.grid_columnconfigure(
            0,
            weight=0
        )

        self.grid_columnconfigure(
            1,
            weight=1
        )

        self.grid_rowconfigure(
            1,
            weight=1
        )

    # ==========================================================
    # HEADER
    # ==========================================================

    def _build_header(self):

        header = ctk.CTkFrame(
            self,
            height=86,
            corner_radius=0,
            fg_color=self.PANEL
        )

        header.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="nsew"
        )

        header.grid_columnconfigure(
            1,
            weight=1
        )

        brand = ctk.CTkLabel(
            header,
            text="MAR // V2",
            font=ctk.CTkFont(
                size=25,
                weight="bold"
            ),
            text_color=self.CYAN
        )

        brand.grid(
            row=0,
            column=0,
            padx=(30, 14),
            pady=(17, 0),
            sticky="w"
        )

        title = ctk.CTkLabel(
            header,
            text="MARKET RESEARCH AGENT",
            font=ctk.CTkFont(
                size=12,
                weight="bold"
            ),
            text_color=self.TEXT_MUTED
        )

        title.grid(
            row=1,
            column=0,
            padx=(31, 0),
            pady=(0, 16),
            sticky="w"
        )

        terminal_label = ctk.CTkLabel(
            header,
            text="S&P 500 ANALYTICS TERMINAL",
            font=ctk.CTkFont(
                size=12
            ),
            text_color=self.TEXT_SECONDARY
        )

        terminal_label.grid(
            row=0,
            column=1,
            rowspan=2,
            sticky="w"
        )

        self.connection_badge = ctk.CTkLabel(
            header,
            text="●  SYSTEM READY",
            font=ctk.CTkFont(
                size=11,
                weight="bold"
            ),
            text_color=self.GREEN
        )

        self.connection_badge.grid(
            row=0,
            column=2,
            rowspan=2,
            padx=32,
            sticky="e"
        )

    # ==========================================================
    # SIDEBAR
    # ==========================================================

    def _build_sidebar(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=360,
            corner_radius=0,
            fg_color="#070D19"
        )

        self.sidebar.grid(
            row=1,
            column=0,
            sticky="nsew"
        )

        self.sidebar.grid_columnconfigure(
            0,
            weight=1
        )

        title = ctk.CTkLabel(
            self.sidebar,
            text="ANALYSIS PARAMETERS",
            font=ctk.CTkFont(
                size=14,
                weight="bold"
            ),
            text_color=self.TEXT_PRIMARY
        )

        title.grid(
            row=0,
            column=0,
            padx=26,
            pady=(25, 18),
            sticky="w"
        )

        today = dt.today().date()

        one_year_ago = (
            today - timedelta(days=365)
        )

        self._section_label(
            "DATE RANGE",
            row=1
        )

        self._build_date_selector(
            label="START",
            row=2,
            prefix="start",
            default_date=one_year_ago
        )

        self._build_date_selector(
            label="END",
            row=3,
            prefix="end",
            default_date=today
        )

        self._section_label(
            "ROLLING WINDOW",
            row=4
        )

        self.period_entry = ctk.CTkEntry(
            self.sidebar,
            height=42,
            corner_radius=9,
            placeholder_text="e.g. 20 trading days",
            fg_color=self.CARD,
            border_color=self.BORDER
        )

        self.period_entry.grid(
            row=5,
            column=0,
            padx=26,
            pady=(0, 20),
            sticky="ew"
        )

        self.period_entry.insert(
            0,
            "20"
        )

        self._section_label(
            "OUTPUT",
            row=6
        )

        self.excel_path_entry = ctk.CTkEntry(
            self.sidebar,
            height=40,
            corner_radius=9,
            placeholder_text="Excel report",
            fg_color=self.CARD,
            border_color=self.BORDER
        )

        self.excel_path_entry.grid(
            row=7,
            column=0,
            padx=26,
            pady=(0, 7),
            sticky="ew"
        )

        ctk.CTkButton(
            self.sidebar,
            text="SELECT EXCEL FILE",
            height=32,
            corner_radius=8,
            fg_color=self.CARD_LIGHT,
            hover_color="#1A2E4A",
            command=self._choose_excel_path
        ).grid(
            row=8,
            column=0,
            padx=26,
            pady=(0, 11),
            sticky="ew"
        )

        self.graphs_path_entry = ctk.CTkEntry(
            self.sidebar,
            height=40,
            corner_radius=9,
            placeholder_text="Graphs folder",
            fg_color=self.CARD,
            border_color=self.BORDER
        )

        self.graphs_path_entry.grid(
            row=9,
            column=0,
            padx=26,
            pady=(0, 7),
            sticky="ew"
        )

        ctk.CTkButton(
            self.sidebar,
            text="SELECT GRAPH FOLDER",
            height=32,
            corner_radius=8,
            fg_color=self.CARD_LIGHT,
            hover_color="#1A2E4A",
            command=self._choose_graphs_folder
        ).grid(
            row=10,
            column=0,
            padx=26,
            pady=(0, 22),
            sticky="ew"
        )

        self.run_button = ctk.CTkButton(
            self.sidebar,
            text="RUN MARKET ANALYSIS",
            height=50,
            corner_radius=11,
            font=ctk.CTkFont(
                size=14,
                weight="bold"
            ),
            fg_color=self.BLUE,
            hover_color="#1B67E8",
            command=self._start_analysis
        )

        self.run_button.grid(
            row=11,
            column=0,
            padx=26,
            pady=(0, 12),
            sticky="ew"
        )

        self.progress = ctk.CTkProgressBar(
            self.sidebar,
            height=5,
            mode="indeterminate",
            progress_color=self.CYAN,
            fg_color=self.CARD_LIGHT
        )

        self.progress.grid(
            row=12,
            column=0,
            padx=26,
            pady=(0, 11),
            sticky="ew"
        )

        self.progress.set(0)

        self.status_label = ctk.CTkLabel(
            self.sidebar,
            text="Awaiting configuration",
            wraplength=300,
            justify="left",
            font=ctk.CTkFont(
                size=11
            ),
            text_color=self.TEXT_MUTED
        )

        self.status_label.grid(
            row=13,
            column=0,
            padx=26,
            pady=(0, 22),
            sticky="w"
        )

    def _section_label(
        self,
        text,
        row
    ):

        label = ctk.CTkLabel(
            self.sidebar,
            text=text,
            font=ctk.CTkFont(
                size=10,
                weight="bold"
            ),
            text_color=self.TEXT_MUTED
        )

        label.grid(
            row=row,
            column=0,
            padx=26,
            pady=(0, 7),
            sticky="w"
        )

    # ==========================================================
    # DATE SELECTORS
    # ==========================================================

    def _build_date_selector(
        self,
        label,
        row,
        prefix,
        default_date
    ):

        card = ctk.CTkFrame(
            self.sidebar,
            corner_radius=10,
            fg_color=self.CARD,
            border_width=1,
            border_color=self.BORDER
        )

        card.grid(
            row=row,
            column=0,
            padx=26,
            pady=(0, 10),
            sticky="ew"
        )

        card.grid_columnconfigure(
            (0, 1, 2),
            weight=1
        )

        label_widget = ctk.CTkLabel(
            card,
            text=label,
            font=ctk.CTkFont(
                size=9,
                weight="bold"
            ),
            text_color=self.TEXT_MUTED
        )

        label_widget.grid(
            row=0,
            column=0,
            columnspan=3,
            padx=12,
            pady=(9, 4),
            sticky="w"
        )

        current_year = dt.today().year

        years = [
            str(year)
            for year in range(
                current_year,
                1989,
                -1
            )
        ]

        months = [
            f"{month:02d}"
            for month in range(1, 13)
        ]

        maximum_day = calendar.monthrange(
            default_date.year,
            default_date.month
        )[1]

        days = [
            f"{day:02d}"
            for day in range(
                1,
                maximum_day + 1
            )
        ]

        year_var = ctk.StringVar(
            value=str(default_date.year)
        )

        month_var = ctk.StringVar(
            value=f"{default_date.month:02d}"
        )

        day_var = ctk.StringVar(
            value=f"{default_date.day:02d}"
        )

        year_menu = ctk.CTkOptionMenu(
            card,
            values=years,
            variable=year_var,
            fg_color=self.CARD_LIGHT,
            button_color="#1A3151",
            button_hover_color="#234467",
            command=lambda _:
                self._update_days(prefix)
        )

        month_menu = ctk.CTkOptionMenu(
            card,
            values=months,
            variable=month_var,
            fg_color=self.CARD_LIGHT,
            button_color="#1A3151",
            button_hover_color="#234467",
            command=lambda _:
                self._update_days(prefix)
        )

        day_menu = ctk.CTkOptionMenu(
            card,
            values=days,
            variable=day_var,
            fg_color=self.CARD_LIGHT,
            button_color="#1A3151",
            button_hover_color="#234467"
        )

        year_menu.grid(
            row=1,
            column=0,
            padx=(10, 4),
            pady=(0, 10),
            sticky="ew"
        )

        month_menu.grid(
            row=1,
            column=1,
            padx=4,
            pady=(0, 10),
            sticky="ew"
        )

        day_menu.grid(
            row=1,
            column=2,
            padx=(4, 10),
            pady=(0, 10),
            sticky="ew"
        )

        setattr(
            self,
            f"{prefix}_year_var",
            year_var
        )

        setattr(
            self,
            f"{prefix}_month_var",
            month_var
        )

        setattr(
            self,
            f"{prefix}_day_var",
            day_var
        )

        setattr(
            self,
            f"{prefix}_day_menu",
            day_menu
        )

    def _update_days(
        self,
        prefix
    ):

        year_var = getattr(
            self,
            f"{prefix}_year_var"
        )

        month_var = getattr(
            self,
            f"{prefix}_month_var"
        )

        day_var = getattr(
            self,
            f"{prefix}_day_var"
        )

        day_menu = getattr(
            self,
            f"{prefix}_day_menu"
        )

        year = int(
            year_var.get()
        )

        month = int(
            month_var.get()
        )

        maximum_day = calendar.monthrange(
            year,
            month
        )[1]

        days = [
            f"{day:02d}"
            for day in range(
                1,
                maximum_day + 1
            )
        ]

        current_day = int(
            day_var.get()
        )

        current_day = min(
            current_day,
            maximum_day
        )

        day_menu.configure(
            values=days
        )

        day_var.set(
            f"{current_day:02d}"
        )

    def _get_selected_date(
        self,
        prefix
    ):

        year = getattr(
            self,
            f"{prefix}_year_var"
        ).get()

        month = getattr(
            self,
            f"{prefix}_month_var"
        ).get()

        day = getattr(
            self,
            f"{prefix}_day_var"
        ).get()

        return f"{year}-{month}-{day}"

    # ==========================================================
    # MAIN PANEL
    # ==========================================================

    def _build_main_panel(self):

        self.main_panel = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color=self.BACKGROUND
        )

        self.main_panel.grid(
            row=1,
            column=1,
            sticky="nsew"
        )

        self.main_panel.grid_columnconfigure(
            0,
            weight=1
        )

        self.main_panel.grid_rowconfigure(
            3,
            weight=1
        )

        hero = ctk.CTkLabel(
            self.main_panel,
            text="Market Universe",
            font=ctk.CTkFont(
                size=31,
                weight="bold"
            ),
            text_color=self.TEXT_PRIMARY
        )

        hero.grid(
            row=0,
            column=0,
            padx=38,
            pady=(30, 3),
            sticky="w"
        )

        helper = ctk.CTkLabel(
            self.main_panel,
            text=(
                "Search by ticker symbol or company name "
                "and build your analysis universe."
            ),
            font=ctk.CTkFont(
                size=13
            ),
            text_color=self.TEXT_SECONDARY
        )

        helper.grid(
            row=1,
            column=0,
            padx=38,
            pady=(0, 20),
            sticky="w"
        )

        search_card = ctk.CTkFrame(
            self.main_panel,
            corner_radius=14,
            fg_color=self.CARD,
            border_width=1,
            border_color=self.BORDER
        )

        search_card.grid(
            row=2,
            column=0,
            padx=38,
            pady=(0, 17),
            sticky="ew"
        )

        search_card.grid_columnconfigure(
            0,
            weight=1
        )

        self.search_entry = ctk.CTkEntry(
            search_card,
            height=50,
            corner_radius=10,
            placeholder_text=(
                "Search ticker or company — "
                "e.g. AAPL, Apple, Microsoft..."
            ),
            font=ctk.CTkFont(
                size=14
            ),
            fg_color="#101B2E",
            border_color="#29405F"
        )

        self.search_entry.grid(
            row=0,
            column=0,
            padx=(16, 10),
            pady=16,
            sticky="ew"
        )

        self.search_entry.bind(
            "<KeyRelease>",
            self._refresh_search_results
        )

        self.search_entry.bind(
            "<Return>",
            self._add_first_search_result
        )

        self.selected_counter = ctk.CTkLabel(
            search_card,
            text="0 SELECTED",
            width=110,
            font=ctk.CTkFont(
                size=11,
                weight="bold"
            ),
            text_color=self.CYAN
        )

        self.selected_counter.grid(
            row=0,
            column=1,
            padx=10
        )

        clear_button = ctk.CTkButton(
            search_card,
            text="CLEAR",
            width=80,
            height=36,
            corner_radius=8,
            fg_color=self.CARD_LIGHT,
            hover_color="#283C5B",
            command=self._clear_selected_tickers
        )

        clear_button.grid(
            row=0,
            column=2,
            padx=(0, 16)
        )

        content = ctk.CTkFrame(
            self.main_panel,
            fg_color="transparent"
        )

        content.grid(
            row=3,
            column=0,
            padx=38,
            pady=(0, 28),
            sticky="nsew"
        )

        content.grid_columnconfigure(
            0,
            weight=1
        )

        content.grid_columnconfigure(
            1,
            weight=1
        )

        content.grid_rowconfigure(
            1,
            weight=1
        )

        self._content_title(
            content,
            "SEARCH RESULTS",
            column=0
        )

        self._content_title(
            content,
            "SELECTED UNIVERSE",
            column=1
        )

        self.results_frame = ctk.CTkScrollableFrame(
            content,
            corner_radius=14,
            fg_color=self.PANEL,
            border_width=1,
            border_color=self.BORDER
        )

        self.results_frame.grid(
            row=1,
            column=0,
            padx=(0, 9),
            sticky="nsew"
        )

        self.results_frame.grid_columnconfigure(
            0,
            weight=1
        )

        self.selected_frame = ctk.CTkScrollableFrame(
            content,
            corner_radius=14,
            fg_color=self.PANEL,
            border_width=1,
            border_color=self.BORDER
        )

        self.selected_frame.grid(
            row=1,
            column=1,
            padx=(9, 0),
            sticky="nsew"
        )

        self.selected_frame.grid_columnconfigure(
            0,
            weight=1
        )

    def _content_title(
        self,
        parent,
        text,
        column
    ):

        label = ctk.CTkLabel(
            parent,
            text=text,
            font=ctk.CTkFont(
                size=10,
                weight="bold"
            ),
            text_color=self.TEXT_MUTED
        )

        label.grid(
            row=0,
            column=column,
            padx=(
                (0, 9)
                if column == 0
                else (9, 0)
            ),
            pady=(0, 7),
            sticky="w"
        )

    # ==========================================================
    # SEARCH
    # ==========================================================

    def _get_search_matches(
        self,
        query
    ):

        query = " ".join(
            query
            .strip()
            .upper()
            .split()
        )

        selected = set(
            self.selected_tickers
        )

        if not query:

            return [
                item
                for item in self.catalog
                if item["symbol"] not in selected
            ][:50]

        query_tokens = query.split()

        ranked_matches = []

        for item in self.catalog:

            symbol = item["symbol"]

            if symbol in selected:
                continue

            company = (
                item["company"]
                .upper()
            )

            searchable = (
                f"{symbol} {company}"
            )

            if not all(
                token in searchable
                for token in query_tokens
            ):
                continue

            if symbol == query:
                score = 0

            elif symbol.startswith(query):
                score = 1

            elif company == query:
                score = 2

            elif company.startswith(query):
                score = 3

            elif any(
                word.startswith(query)
                for word in company.split()
            ):
                score = 4

            elif query in symbol:
                score = 5

            else:
                score = 6

            ranked_matches.append(
                (
                    score,
                    symbol,
                    item
                )
            )

        ranked_matches.sort(
            key=lambda result: (
                result[0],
                result[1]
            )
        )

        return [
            result[2]
            for result in ranked_matches[:50]
        ]

    def _refresh_search_results(
        self,
        event=None
    ):

        for widget in (
            self.results_frame
            .winfo_children()
        ):
            widget.destroy()

        query = (
            self.search_entry
            .get()
        )

        matches = self._get_search_matches(
            query
        )

        if not matches:

            ctk.CTkLabel(
                self.results_frame,
                text="No matching companies found.",
                text_color=self.TEXT_MUTED
            ).grid(
                row=0,
                column=0,
                padx=16,
                pady=18,
                sticky="w"
            )

            return

        for row, item in enumerate(
            matches
        ):

            symbol = item["symbol"]
            company = item["company"]

            result_card = ctk.CTkFrame(
                self.results_frame,
                corner_radius=10,
                fg_color=self.CARD
            )

            result_card.grid(
                row=row,
                column=0,
                padx=7,
                pady=4,
                sticky="ew"
            )

            result_card.grid_columnconfigure(
                0,
                weight=1
            )

            symbol_label = ctk.CTkLabel(
                result_card,
                text=symbol,
                font=ctk.CTkFont(
                    size=13,
                    weight="bold"
                ),
                text_color=self.TEXT_PRIMARY
            )

            symbol_label.grid(
                row=0,
                column=0,
                padx=(13, 6),
                pady=(8, 0),
                sticky="w"
            )

            company_label = ctk.CTkLabel(
                result_card,
                text=company,
                font=ctk.CTkFont(
                    size=10
                ),
                text_color=self.TEXT_SECONDARY
            )

            company_label.grid(
                row=1,
                column=0,
                padx=(13, 6),
                pady=(0, 8),
                sticky="w"
            )

            add_button = ctk.CTkButton(
                result_card,
                text="ADD",
                width=55,
                height=30,
                corner_radius=7,
                fg_color="#163A62",
                hover_color=self.BLUE,
                command=lambda ticker=symbol:
                    self._add_ticker(ticker)
            )

            add_button.grid(
                row=0,
                column=1,
                rowspan=2,
                padx=9,
                pady=9
            )

    def _add_first_search_result(
        self,
        event=None
    ):

        matches = self._get_search_matches(
            self.search_entry.get()
        )

        if matches:
            self._add_ticker(
                matches[0]["symbol"]
            )

    # ==========================================================
    # TICKER SELECTION
    # ==========================================================

    def _add_ticker(
        self,
        ticker
    ):

        if ticker not in self.selected_tickers:

            self.selected_tickers.append(
                ticker
            )

            self.selected_tickers.sort()

        self.search_entry.delete(
            0,
            "end"
        )

        self._refresh_search_results()
        self._refresh_selected_tickers()

    def _remove_ticker(
        self,
        ticker
    ):

        if ticker in self.selected_tickers:

            self.selected_tickers.remove(
                ticker
            )

        self._refresh_search_results()
        self._refresh_selected_tickers()

    def _clear_selected_tickers(self):

        self.selected_tickers.clear()

        self._refresh_search_results()
        self._refresh_selected_tickers()

    def _refresh_selected_tickers(self):

        for widget in (
            self.selected_frame
            .winfo_children()
        ):
            widget.destroy()

        self.selected_counter.configure(
            text=(
                f"{len(self.selected_tickers)} "
                "SELECTED"
            )
        )

        if not self.selected_tickers:

            ctk.CTkLabel(
                self.selected_frame,
                text=(
                    "Selected equities will "
                    "appear here."
                ),
                text_color=self.TEXT_MUTED
            ).grid(
                row=0,
                column=0,
                padx=16,
                pady=18,
                sticky="w"
            )

            return

        company_lookup = {
            item["symbol"]:
                item["company"]
            for item in self.catalog
        }

        for row, ticker in enumerate(
            self.selected_tickers
        ):

            card = ctk.CTkFrame(
                self.selected_frame,
                corner_radius=10,
                fg_color=self.CARD
            )

            card.grid(
                row=row,
                column=0,
                padx=7,
                pady=4,
                sticky="ew"
            )

            card.grid_columnconfigure(
                0,
                weight=1
            )

            ctk.CTkLabel(
                card,
                text=ticker,
                font=ctk.CTkFont(
                    size=13,
                    weight="bold"
                ),
                text_color=self.CYAN
            ).grid(
                row=0,
                column=0,
                padx=13,
                pady=(8, 0),
                sticky="w"
            )

            ctk.CTkLabel(
                card,
                text=company_lookup.get(
                    ticker,
                    ""
                ),
                font=ctk.CTkFont(
                    size=10
                ),
                text_color=self.TEXT_SECONDARY
            ).grid(
                row=1,
                column=0,
                padx=13,
                pady=(0, 8),
                sticky="w"
            )

            ctk.CTkButton(
                card,
                text="×",
                width=32,
                height=30,
                corner_radius=7,
                fg_color="#18263C",
                hover_color="#7A2633",
                command=lambda t=ticker:
                    self._remove_ticker(t)
            ).grid(
                row=0,
                column=1,
                rowspan=2,
                padx=9
            )

    # ==========================================================
    # FILE PICKERS
    # ==========================================================

    def _choose_excel_path(self):

        file_path = filedialog.asksaveasfilename(
            title="Choose Excel output",
            defaultextension=".xlsx",
            filetypes=[
                (
                    "Excel workbook",
                    "*.xlsx"
                )
            ]
        )

        if file_path:

            self.excel_path_entry.delete(
                0,
                "end"
            )

            self.excel_path_entry.insert(
                0,
                file_path
            )

    def _choose_graphs_folder(self):

        folder = filedialog.askdirectory(
            title="Choose graphs output folder"
        )

        if folder:

            self.graphs_path_entry.delete(
                0,
                "end"
            )

            self.graphs_path_entry.insert(
                0,
                folder
            )

    # ==========================================================
    # INPUT VALIDATION
    # ==========================================================

    def _read_inputs(self):

        if not self.selected_tickers:
            raise ValueError(
                "Select at least one ticker."
            )

        start_date = (
            self._get_selected_date(
                "start"
            )
        )

        end_date = (
            self._get_selected_date(
                "end"
            )
        )

        start_dt = dt.strptime(
            start_date,
            "%Y-%m-%d"
        )

        end_dt = dt.strptime(
            end_date,
            "%Y-%m-%d"
        )

        if start_dt >= end_dt:
            raise ValueError(
                "Start date must be earlier "
                "than end date."
            )

        if (
            end_dt.date()
            > dt.today().date()
        ):
            raise ValueError(
                "End date cannot be in the future."
            )

        period_text = (
            self.period_entry
            .get()
            .strip()
        )

        try:
            period = int(
                period_text
            )

        except ValueError as exc:
            raise ValueError(
                "Rolling period must be an integer."
            ) from exc

        if period < 2:
            raise ValueError(
                "Rolling period must be at least 2."
            )

        excel_path = (
            self.excel_path_entry
            .get()
            .strip()
        )

        graphs_folder = (
            self.graphs_path_entry
            .get()
            .strip()
        )

        if not excel_path:
            raise ValueError(
                "Choose an Excel output path."
            )

        if not graphs_folder:
            raise ValueError(
                "Choose a graphs output folder."
            )

        if not excel_path.lower().endswith(
            ".xlsx"
        ):
            excel_path += ".xlsx"

        return {
            "tickers":
                self.selected_tickers.copy(),

            "start_date":
                start_date,

            "end_date":
                end_date,

            "period":
                period,

            "excel_path":
                excel_path,

            "graphs_folder":
                graphs_folder
        }

    # ==========================================================
    # ANALYSIS
    # ==========================================================

    def _start_analysis(self):

        try:
            inputs = self._read_inputs()

        except Exception as exc:

            messagebox.showerror(
                "Invalid configuration",
                str(exc)
            )

            return

        self._set_busy_state(
            True,
            "Downloading market data..."
        )

        worker = threading.Thread(
            target=self._run_analysis_worker,
            args=(inputs,),
            daemon=True
        )

        worker.start()

    def _run_analysis_worker(
        self,
        inputs
    ):

        try:

            excel_path = inputs[
                "excel_path"
            ]

            graphs_folder = inputs[
                "graphs_folder"
            ]

            excel_parent = os.path.dirname(
                excel_path
            )

            if excel_parent:

                os.makedirs(
                    excel_parent,
                    exist_ok=True
                )

            os.makedirs(
                graphs_folder,
                exist_ok=True
            )

            raw_data = (
                self.dm
                .download_data_from_yf(
                    inputs["tickers"],
                    inputs["start_date"],
                    inputs["end_date"]
                )
            )

            self.after(
                0,
                lambda:
                    self.status_label.configure(
                        text=(
                            "Validating market data..."
                        )
                    )
            )

            clean_data = (
                self.dm
                .clean_df(
                    raw_data
                )
            )

            self.after(
                0,
                lambda:
                    self.status_label.configure(
                        text=(
                            "Generating Excel analytics..."
                        )
                    )
            )

            exporter = (
                export_manager
                .Export_Manager(
                    clean_data
                )
            )

            exporter.export_to_excel(
                excel_path,
                inputs["period"]
            )

            self.after(
                0,
                lambda:
                    self.status_label.configure(
                        text=(
                            "Rendering financial charts..."
                        )
                    )
            )

            plotter = (
                plot_manager
                .Plot_Manager(
                    clean_data
                )
            )

            plotter.save_all_graphs(
                graphs_folder,
                inputs["period"]
            )

            self.after(
                0,
                lambda:
                    self._analysis_finished(
                        excel_path,
                        graphs_folder
                    )
            )

        except Exception as exc:

            self.after(
                0,
                lambda error=exc:
                    self._analysis_failed(
                        error
                    )
            )

    def _set_busy_state(
        self,
        busy,
        status_text
    ):

        if busy:

            self.run_button.configure(
                state="disabled",
                text="ANALYSIS ACTIVE..."
            )

            self.progress.start()

            self.connection_badge.configure(
                text="●  ANALYSIS ACTIVE",
                text_color=self.CYAN
            )

        else:

            self.run_button.configure(
                state="normal",
                text="RUN MARKET ANALYSIS"
            )

            self.progress.stop()
            self.progress.set(0)

            self.connection_badge.configure(
                text="●  SYSTEM READY",
                text_color=self.GREEN
            )

        self.status_label.configure(
            text=status_text
        )

    def _analysis_finished(
        self,
        excel_path,
        graphs_folder
    ):

        self._set_busy_state(
            False,
            "Analysis completed successfully."
        )

        messagebox.showinfo(
            "Analysis complete",
            (
                "Market analysis completed successfully."
                "\n\n"
                f"Excel:\n{excel_path}"
                "\n\n"
                f"Graphs:\n{graphs_folder}"
            )
        )

    def _analysis_failed(
        self,
        error
    ):

        self._set_busy_state(
            False,
            f"Analysis failed: {error}"
        )

        messagebox.showerror(
            "Analysis failed",
            str(error)
        )

    # ==========================================================
    # PUBLIC ENTRY POINT
    # ==========================================================

    def run(self):
        """Start the GUI event loop."""

        self.mainloop()