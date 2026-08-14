from . import Ticker_Catalog_Manager
from . import Initial_Setup
from .Mar_V2 import Mar_V2


def run_application(catalog_path, dates_path):

    # 1. Create required files if they don't exist
    Initial_Setup.initial_set_up(
        catalog_path,
        dates_path
    )

    # 2. Create catalog manager
    tc = Ticker_Catalog_Manager.TickerCatalogManager()

    # 3. Check if catalog needs updating
    tc.check_catalog(
        catalog_path,
        dates_path
    )

    # 4. Load ticker catalog
    catalog = tc.load_csv_catalog(
        catalog_path
    )

    # 5. Start GUI
    app = Mar_V2(catalog)

    app.run()