import pandas as pd
import requests 
from io import StringIO




def request_url():

    url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"

    headers = {"User-Agent": "Market_Research_Agent_V2 (contact: thodasgiannis@gmail.com)"}

    response = requests.get(url,headers = headers,timeout=15)

    response.raise_for_status()

    html_buffer  = StringIO(response.text)

    tables_from_wiki = pd.read_html(html_buffer,attrs={"id":"constituents"})

    tickers_series = tables_from_wiki[0]["Symbol"]

    return tickers_series