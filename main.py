"""Entry point for the Market Research Agent application."""

import os

from source.app_runner import run_application


def main() -> None:
    """Initialize application paths and start the Market Research Agent."""

    local_app_data = os.getenv("LOCALAPPDATA")

    if local_app_data is None:
        raise RuntimeError(
            "LOCALAPPDATA environment variable is not available."
        )

    data_folder = os.path.join(
        local_app_data,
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