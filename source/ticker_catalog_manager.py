"""Manage the local S&P 500 ticker catalog and update metadata."""

import csv
import json
from datetime import date, datetime, timedelta

from . import request as rq


class TickerCatalogManager:
    """Download, store, load, and refresh the S&P 500 catalog."""

    def __init__(self):
        self.last_checked = None
        self.last_updated = None
        self.catalog = None

    def download_catalog(self):
        """Download and normalize ticker symbols and company names."""

        catalog_df = rq.request_url()

        catalog = []

        for _, row in catalog_df.iterrows():

            symbol = (
                str(row["Symbol"])
                .strip()
                .upper()
                .replace(".", "-")
            )

            company = str(row["Security"]).strip()

            if not symbol:
                raise ValueError(
                    "Downloaded catalog contains an empty ticker symbol."
                )

            if not company:
                raise ValueError(
                    f"Company name is missing for {symbol}."
                )

            catalog.append({
                "symbol": symbol,
                "company": company
            })

        symbols = [
            item["symbol"]
            for item in catalog
        ]

        if len(symbols) != len(set(symbols)):
            raise ValueError(
                "Downloaded catalog contains duplicate ticker symbols."
            )

        if not catalog:
            raise ValueError(
                "Downloaded ticker catalog is empty."
            )

        self.catalog = catalog

        return self.catalog

    def set_initial_dates(self, current_date):
        """Set initial catalog check and update dates."""

        if not isinstance(current_date, str):
            raise TypeError(
                "Current date must be a string "
                "in the format YYYY-MM-DD."
            )

        try:
            parsed_date = datetime.strptime(
                current_date,
                "%Y-%m-%d"
            ).date()

        except ValueError as exc:
            raise ValueError(
                "Current date must use the format YYYY-MM-DD."
            ) from exc

        if parsed_date > date.today():
            raise ValueError(
                "Current date cannot be in the future."
            )

        self.last_checked = parsed_date
        self.last_updated = parsed_date

    def save_catalog(self, file_path):
        """Save the ticker catalog to CSV."""

        if not isinstance(file_path, str):
            raise TypeError(
                "File path must be a string."
            )

        file_path = file_path.strip()

        if not file_path:
            raise ValueError(
                "File path cannot be empty."
            )

        if not isinstance(self.catalog, list):
            raise TypeError(
                "Catalog must be a list."
            )

        if not self.catalog:
            raise ValueError(
                "Catalog cannot be empty."
            )

        with open(
            file_path,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=["Symbol", "Company"]
            )

            writer.writeheader()

            for item in self.catalog:

                symbol = item.get(
                    "symbol",
                    ""
                ).strip()

                company = item.get(
                    "company",
                    ""
                ).strip()

                if not symbol:
                    raise ValueError(
                        "Catalog contains an empty ticker symbol."
                    )

                writer.writerow({
                    "Symbol": symbol,
                    "Company": company
                })

        return file_path

    def save_dates(self, file_path):
        """Save catalog check and update dates to JSON."""

        if not isinstance(file_path, str):
            raise TypeError(
                "File path must be a string."
            )

        file_path = file_path.strip()

        if not file_path:
            raise ValueError(
                "File path cannot be empty."
            )

        if not isinstance(self.last_checked, date):
            raise TypeError(
                "last_checked must be a date."
            )

        if not isinstance(self.last_updated, date):
            raise TypeError(
                "last_updated must be a date."
            )

        today = date.today()

        if self.last_checked > today:
            raise ValueError(
                "last_checked cannot be in the future."
            )

        if self.last_updated > today:
            raise ValueError(
                "last_updated cannot be in the future."
            )

        if self.last_updated > self.last_checked:
            raise ValueError(
                "last_updated cannot be later than last_checked."
            )

        dates = {
            "Last_Checked":
                self.last_checked.isoformat(),

            "Last_Updated":
                self.last_updated.isoformat()
        }

        with open(
            file_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                dates,
                file,
                indent=4
            )

        return file_path

    def load_csv_catalog(self, file_path):
        """Load ticker symbols and company names from CSV."""

        if not isinstance(file_path, str):
            raise TypeError(
                "File path must be a string."
            )

        file_path = file_path.strip()

        if not file_path:
            raise ValueError(
                "File path cannot be empty."
            )

        catalog = []

        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            required_columns = {
                "Symbol",
                "Company"
            }

            if (
                reader.fieldnames is None
                or not required_columns.issubset(
                    reader.fieldnames
                )
            ):
                raise ValueError(
                    "Ticker catalog uses an outdated or invalid format."
                )

            for row in reader:

                symbol = (
                    row["Symbol"]
                    .strip()
                    .upper()
                )

                company = (
                    row["Company"]
                    .strip()
                )

                if symbol:
                    catalog.append({
                        "symbol": symbol,
                        "company": company
                    })

        if not catalog:
            raise ValueError(
                "Ticker catalog file is empty."
            )

        symbols = [
            item["symbol"]
            for item in catalog
        ]

        if len(symbols) != len(set(symbols)):
            raise ValueError(
                "Ticker catalog contains duplicate ticker symbols."
            )

        self.catalog = catalog

        return self.catalog

    def load_dates(self, file_path):
        """Load and validate catalog update dates."""

        if not isinstance(file_path, str):
            raise TypeError(
                "File path must be a string."
            )

        file_path = file_path.strip()

        if not file_path:
            raise ValueError(
                "File path cannot be empty."
            )

        try:

            with open(
                file_path,
                "r",
                encoding="utf-8"
            ) as file:

                dates = json.load(file)

            last_checked = date.fromisoformat(
                dates["Last_Checked"]
            )

            last_updated = date.fromisoformat(
                dates["Last_Updated"]
            )

        except (
            json.JSONDecodeError,
            KeyError,
            TypeError,
            ValueError
        ) as exc:

            raise ValueError(
                "Catalog dates file is invalid or corrupted."
            ) from exc

        today = date.today()

        if last_checked > today:
            raise ValueError(
                "Last checked date cannot be in the future."
            )

        if last_updated > today:
            raise ValueError(
                "Last updated date cannot be in the future."
            )

        if last_updated > last_checked:
            raise ValueError(
                "Last updated date cannot be later "
                "than last checked date."
            )

        self.last_checked = last_checked
        self.last_updated = last_updated

        return {
            "Last_Checked":
                self.last_checked,

            "Last_Updated":
                self.last_updated
        }

    def check_catalog(
        self,
        catalog_path,
        dates_path
    ):
        """Refresh the catalog when seven days have passed."""

        if not isinstance(catalog_path, str):
            raise TypeError(
                "Catalog path must be a string."
            )

        if not isinstance(dates_path, str):
            raise TypeError(
                "Dates path must be a string."
            )

        catalog_path = catalog_path.strip()
        dates_path = dates_path.strip()

        if not catalog_path:
            raise ValueError(
                "Catalog path cannot be empty."
            )

        if not dates_path:
            raise ValueError(
                "Dates path cannot be empty."
            )

        self.load_dates(
            dates_path
        )

        today = date.today()

        if (
            today - self.last_checked
            >= timedelta(days=7)
        ):

            old_catalog = self.load_csv_catalog(
                catalog_path
            )

            new_catalog = self.download_catalog()

            old_values = {
                (
                    item["symbol"],
                    item["company"]
                )
                for item in old_catalog
            }

            new_values = {
                (
                    item["symbol"],
                    item["company"]
                )
                for item in new_catalog
            }

            if old_values != new_values:

                self.save_catalog(
                    catalog_path
                )

                self.last_updated = today

            self.last_checked = today

            self.save_dates(
                dates_path
            )