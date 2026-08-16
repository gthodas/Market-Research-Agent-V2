"""Application runner for the Market Research Agent."""

from . import ticker_catalog_manager
from . import initial_setup
from . import gui


def run_application(catalog_path: str, dates_path: str) -> None:
    """Prepare the ticker catalog and launch the application.

    Args:
        catalog_path: Path to the local ticker catalog CSV file.
        dates_path: Path to the catalog dates JSON file.
    """

    initial_setup.initial_set_up(
        catalog_path,
        dates_path
    )

    tc = ticker_catalog_manager.TickerCatalogManager()

    tc.check_catalog(
        catalog_path,
        dates_path
    )

    catalog = tc.load_csv_catalog(
        catalog_path
    )

    app = gui.Mar_V2(catalog)

    app.run()