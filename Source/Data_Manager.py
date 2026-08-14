import pandas as pd
import yfinance as yf
from datetime import datetime
from . import Errors as er

class Data_Manager:

    def __init__(self):
        pass


    def download_data_from_yf(self,data,start_date,end_date):  #θα δεχεται τα tickers σε μορφη λιστας
        if not isinstance(data,list):
            raise TypeError("data must be a list")
        for item in data:
            if not isinstance(item,str):
                raise TypeError("items in data should be strings")

        if not data:
            raise ValueError("data cannot be empty")

        if not isinstance(start_date,str):
            raise TypeError("start_date should be string")

        if not isinstance(end_date,str):
            raise TypeError("end_date should be string")

        try:
            start_date = datetime.strptime(start_date,"%Y-%m-%d")
            end_date= datetime.strptime(end_date,"%Y-%m-%d")
        except ValueError:
            raise ValueError("Not right Format")

        if start_date.date()>=end_date.date():
            raise ValueError("Start date should not be bigger than end_date")

        if end_date.date()>datetime.today().date():
            raise ValueError("end_date should not be in the future")

        df = yf.download(data,start= start_date,end=end_date,auto_adjust=False,progress=False)

        if df.empty:
            raise ValueError("Dataframe is empty")


        return df

    def isvalid(self,df):
        if not isinstance(df,pd.DataFrame):
            raise TypeError("df should be a pd.DataFrame")
        if not isinstance(df.index, pd.DatetimeIndex):
            raise er.NotDateTimeIndexError("Invalid index type: expected a pandas DatetimeIndex.")
            
        if df.index.hasnans:
            raise er.InvalidDateIndexError("The DatetimeIndex contains invalid dates (NaT).")
            
        if df.index.has_duplicates:
            raise er.DuplicateDatesError("The DatetimeIndex contains duplicate dates.")
            
        
            
        if (df.index[:-1] > df.index[1:]).any():
            raise er.UnsortedIndexError("Invalid index order: dates must be sorted chronologically.")

        
        if "Adj Close" not in df.columns.get_level_values(0):
            raise er.AdjCloseNotExistError("Missing required price field: 'Adj Close'.")


        adj_close = df["Adj Close"] #dataframe με type(df.columns) = index

        
            
        for i in adj_close.columns:
            if not pd.api.types.is_any_real_numeric_dtype(adj_close[i]):
                raise er.AdjCloseTypeError("Invalid data type: 'Adj Close' must contain numeric values.")
            if (adj_close[i] <= 0).any():
                raise er.AdjCloseNumericalError("Invalid price data: 'Adj Close' cannot contain zero or negative values.")
            if adj_close[i].count() < 2:
                raise er.AdjCloseLengthError("Insufficient data: 'Adj Close' must contain at least two valid  observations.")

        return True

    def clean_df(self,df):
        if not isinstance(df,(pd.DataFrame)):
            raise TypeError("Not Dataframe")

        df = df.copy()

        while True:
            try:
                if self.isvalid(df):
                    break
        
            except er.NotDateTimeIndexError:
                df.index = pd.to_datetime(df.index)
                    
        
            except er.UnsortedIndexError:
                df = df.sort_index()

        clean_df = df["Adj Close"].dropna()

        return clean_df



        
                   