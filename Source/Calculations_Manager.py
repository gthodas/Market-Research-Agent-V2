import pandas as pd
import numpy as np


class Calculations_Manager:

    def __init__(self):
        pass

    def add_return_columns(self,df): #παιρνει το clean dataframe (Οπου εχει μονο adj close) και προσθετει return columns
        if not isinstance(df,pd.DataFrame):
            raise TypeError("Not dataframe")
        if df.empty:
            raise ValueError("df is empty")

        adj_close = df.copy()

        tickers = adj_close.columns

        metrics = ["Adj Close","Simple Return","Log Return","Wealth Index","Cumulative Return"]



        new_columns  = pd.MultiIndex.from_product([tickers,metrics],names = ["Tickers", "Metric"])

        new_df = pd.DataFrame(index = adj_close.index, columns = new_columns)

        for ticker in tickers:
    
            new_df[(ticker, "Adj Close")] = adj_close[ticker]

            new_df[(ticker, "Simple Return")] = (new_df[(ticker, "Adj Close")].pct_change())

            new_df[(ticker, "Log Return")] = np.log(new_df[(ticker, "Adj Close")] / new_df[(ticker, "Adj Close")].shift(1))

            new_df[(ticker, "Wealth Index")] = (1 + new_df[(ticker, "Simple Return")].fillna(0)).cumprod()

            new_df[(ticker, "Cumulative Return")] = (new_df[(ticker, "Wealth Index")] - 1)

        return new_df  #επιστρεφει df με multiindex (ticker,metrics)


    def calculate_monthly_summary(self,df, as_percent=False): #θα παιρνει returns_df
        

        returns = df.xs(key ="Simple Return", axis =1,level=1)

        invalid_tickers = returns.columns[returns.notna().sum() == 0] # θελουμε να εντοπισουμε πιο ticker δεν εχει καμια εγκυρη αποδοση
        #το .sum() θα δειξει αν σε καποια στηλη ειναι ολα false , ολο αυτο ειναι boolean mask
        if not invalid_tickers.empty: 
            raise ValueError(f"No valid Simple Return values for: {invalid_tickers.tolist()}")


     
        monthly = returns.resample("ME")

        monthly_returns = monthly.apply(lambda x: ((1 + x).prod(min_count =1) - 1))
        monthly_volatility = monthly.std()
        monthly_observations = monthly.count()

        monthly_metrics = ["Monthly Return","Monthly Volatility","Monthly Observations"]

        summary = pd.DataFrame(index = monthly_returns.index,columns = pd.MultiIndex.from_product([returns.columns,monthly_metrics],names =["Tickers","Metric"]))


        scale = 100 if as_percent else 1

        for ticker in summary.columns.get_level_values(0).unique():
            summary[(ticker, "Monthly Return")] = monthly_returns[ticker] * scale
            summary[(ticker, "Monthly Volatility")] = monthly_volatility[ticker] * scale
            summary[(ticker, "Monthly Observations")] = monthly_observations[ticker]
     
           
        return summary


    def calculate_drawdown_table(self,df,as_percent=False): #θα δεχεται το returns df df και θα το κανει add_return
        

        wealth_index = df.xs(key= "Wealth Index", axis= 1, level=1)

        invalid_tickers = wealth_index.columns[wealth_index.notna().sum()==0]

        if not invalid_tickers.empty:
            raise ValueError(f"No valid Wealth Index values for: {invalid_tickers.tolist()}")

        tickers = wealth_index.columns

        metrics = ["Wealth Index","Running Max","Drawdown"]

        drawdown_table = pd.DataFrame(index = wealth_index.index , columns = pd.MultiIndex.from_product([tickers,metrics],names = ["Tickers", "Metric"]))

        if as_percent:
            scale = 100
        else:
            scale =1 

        for i in drawdown_table.columns.get_level_values(0).unique():
            running_max = wealth_index[i].cummax()
            drawdown = wealth_index[i] / running_max - 1

            drawdown_table[(i,"Wealth Index")] = wealth_index[i]
            drawdown_table[(i,"Running Max")]= running_max
            drawdown_table[(i,"Drawdown")] = drawdown *scale

        return drawdown_table


    def summary_drawdown(self,drawdown_table):
        

        summary_drawdown_table = pd.DataFrame(index =drawdown_table.columns.get_level_values(0).unique() ,columns=["Max Drawdown","Max Drawdown Date"])


        for i in summary_drawdown_table.index:
            summary_drawdown_table.loc[i,"Max Drawdown"] = drawdown_table[(i,"Drawdown")].min()
            summary_drawdown_table.loc[i,"Max Drawdown Date"] = drawdown_table[(i,"Drawdown")].idxmin()

        summary_drawdown_table["Max Drawdown"] = pd.to_numeric(summary_drawdown_table["Max Drawdown"])
        summary_drawdown_table["Max Drawdown Date"] = pd.to_datetime(summary_drawdown_table["Max Drawdown Date"])


        return summary_drawdown_table

    def calculate_performance_metrics(self,df, risk_free = 0): #παιρνει returns_df
        
         
        
        returns = df.loc[:,pd.IndexSlice[:,["Adj Close","Simple Return"]]]
    


        tickers  = returns.columns.get_level_values(0).unique()

        for i in tickers:
            counts = returns[i].count()

            if (counts < 2).any():
                raise ValueError(f"{i} must contain at least two valid values "
                    "in both 'Adj Close' and 'Simple Return'.")

        if not isinstance(risk_free,(float,int)) or isinstance(risk_free,bool):
                raise TypeError("Risk free should be a real number")

        performance_metrics_table = pd.DataFrame(index = ["Average Daily Return","Annualized Return",
        "Daily Volatility","Annualized Volatility","Sharpe Ratio","Max Drawdown","Max Drawdown Date",
        "Final Cumulative Return","CAGR"],columns = tickers)

        for i in tickers:
            average_daily_return = returns[i]["Simple Return"].mean()
            annualized_return = average_daily_return * 252
            daily_volatility = returns[i]["Simple Return"].std()
            annualized_volatility = daily_volatility * np.sqrt(252)

            prices = returns[i]["Adj Close"].dropna()
            total_growth = prices.iloc[-1]/prices.iloc[0]
            years = (prices.index[-1]-prices.index[0]).days / 365.25
            
            if years <= 0:
                raise ValueError("Years should be positive")
            
            cagr = total_growth**(1/years)-1

            if annualized_volatility == 0:
                raise ValueError("Annualized volatility cannot be zero.")

            performance_metrics_table.loc["Average Daily Return",i] = average_daily_return
            performance_metrics_table.loc["Daily Volatility", i] = daily_volatility
            performance_metrics_table.loc["Annualized Return",i] = annualized_return
            performance_metrics_table.loc["Annualized Volatility",i] = annualized_volatility
            performance_metrics_table.loc["Sharpe Ratio",i] = (annualized_return - risk_free) / annualized_volatility
            performance_metrics_table.loc["CAGR",i] = cagr


        table = self.calculate_drawdown_table(df)
        summary = self.summary_drawdown(table)

        for i in tickers:
            wealth_index = table[i]["Wealth Index"].dropna()
            final_cumulative_return = wealth_index.iloc[-1] - 1
            
            performance_metrics_table.loc["Max Drawdown",i] = summary.loc[i,"Max Drawdown"]
            performance_metrics_table.loc["Max Drawdown Date",i] = summary.loc[i,"Max Drawdown Date"] 
            performance_metrics_table.loc["Final Cumulative Return",i] =final_cumulative_return
            

        return performance_metrics_table


    def calculate_rolling(self,df,metric,period): #παρνει returns df
        


        if not isinstance(metric, str):
            raise TypeError("Metric should be a string")
    
        metric = metric.strip().lower()
        
        if metric not in ["average","volatility"]:
            raise ValueError("Metric should be either 'average' or 'volatility'")
        
        if isinstance(period, bool) or not isinstance(period, int):
            raise TypeError("Period should be an integer")

        if period < 1:
            raise ValueError("Period should be at least 1")

        if metric == "volatility" and period == 1:
            raise ValueError("Period must be at least 2 for volatility")

        returns = df.xs(key = 'Simple Return', axis =1,level=1)

        tickers = returns.columns.get_level_values(0).unique()

        for i in tickers:
            valid_count = returns[i].count()

            if valid_count < 2:
                raise ValueError(f"{i} must contain at least two valid values")

            if period > valid_count:
                raise ValueError(f"Period {period} exceeds the "
            f"{valid_count} valid return observations for {i}")


        name = f"Rolling {metric} (Days={period})"

        
     
                
        rollings = pd.DataFrame(index = returns.index,columns = pd.MultiIndex.from_product([tickers,[f"Rolling {metric}"]],names=["Ticker", "Metric"]))

        for i in tickers:
            if metric == "average":
                result = returns[i].rolling(period,min_periods = period).mean()
            else:
                result = returns[i].rolling(period,min_periods = period).std()

                
            rollings[i,f"Rolling {metric}"] = result
        
        
        rollings.name = name
        
        return rollings

                


          
            



    



       

        