import os
from . import Ticker_Catalog_Manager
from datetime import datetime as dt


def initial_set_up(catalog_path, dates_path):

    tc = Ticker_Catalog_Manager.TickerCatalogManager()

    # Δημιουργία catalog μόνο αν δεν υπάρχει
    if not os.path.exists(catalog_path):

        tc.download_catalog()

        tc.save_catalog(catalog_path)


    # Δημιουργία dates file μόνο αν δεν υπάρχει
    if not os.path.exists(dates_path):

        current_date = dt.today().strftime("%Y-%m-%d")

        tc.set_initial_dates(current_date)

        tc.save_dates(dates_path)