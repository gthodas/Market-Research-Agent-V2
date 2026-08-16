"""Retrieve the current S&P 500 constituents from Wikipedia."""

from io import StringIO

import pandas as pd
import requests


def request_url() -> pd.DataFrame:
    """Download S&P 500 ticker symbols and company names."""

    url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"

    headers = {
        "User-Agent": "MarketResearchAgent/2.0"
    }

    response = requests.get(
        url,
        headers=headers,
        timeout=15
    )

    response.raise_for_status()

    html_buffer = StringIO(response.text)

    tables = pd.read_html(
        html_buffer,
        attrs={"id": "constituents"}
    )

    if not tables:
        raise ValueError(
            "S&P 500 constituents table was not found."
        )

    constituents = tables[0]

    required_columns = {"Symbol", "Security"}

    if not required_columns.issubset(constituents.columns):
        raise ValueError(
            "S&P 500 constituents table does not contain "
            "the required Symbol and Security columns."
        )

    catalog = constituents[
        ["Symbol", "Security"]
    ].copy()

    if catalog.empty:
        raise ValueError(
            "Downloaded S&P 500 catalog is empty."
        )

    return catalog