"""Initialize the local ticker catalog and update metadata."""

import os
from datetime import datetime as dt

from . import ticker_catalog_manager


def initial_set_up(
    catalog_path,
    dates_path
):
    """Create or repair the application's local catalog files."""

    tc = ticker_catalog_manager.TickerCatalogManager()

    rebuild_required = (
        not os.path.exists(catalog_path)
        or not os.path.exists(dates_path)
    )

    if not rebuild_required:

        try:
            tc.load_csv_catalog(
                catalog_path
            )

            tc.load_dates(
                dates_path
            )

        except (
            OSError,
            TypeError,
            ValueError
        ):
            rebuild_required = True

    if rebuild_required:

        tc.download_catalog()

        tc.save_catalog(
            catalog_path
        )

        current_date = (
            dt.today()
            .strftime("%Y-%m-%d")
        )

        tc.set_initial_dates(
            current_date
        )

        tc.save_dates(
            dates_path
        )