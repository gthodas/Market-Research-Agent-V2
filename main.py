import os

from Source.App_Runner import run_application


def main():

    data_folder = os.path.join(
        os.environ["LOCALAPPDATA"],
        "MarketResearchAgent"
    )

    os.makedirs(
        data_folder,
        exist_ok=True
    )

    catalog_path = os.path.join(
        data_folder,
        "ticker_catalog.csv"
    )

    dates_path = os.path.join(
        data_folder,
        "catalog_dates.json"
    )

    run_application(
        catalog_path,
        dates_path
    )


if __name__ == "__main__":
    main()