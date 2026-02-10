import yfinance as yf
import requests
import pandas as pd
from datetime import datetime, timedelta
import time
import os
from dotenv import load_dotenv

load_dotenv()

class DataCollector:
    def __init__(self):
        self.alpha_vantage_key = os.getenv('ALPHA_VANTAGE_KEY')
        self.iex_cloud_key = os.getenv('IEX_CLOUD_KEY')
        self.fred_key = os.getenv('FRED_API_KEY')
    
    def get_yfinance_data(self, ticker, period='1mo'):
        try:
            stock = yf.Ticker(ticker)
            df = stock.history(period=period)
            return df
        except Exception as e:
            print(f"Error obteniendo datos de Yahoo Finance: {e}")
            return None
    
    def get_alpha_vantage_data(self, ticker):
        if not self.alpha_vantage_key:
            return None
        try:
            from alpha_vantage.timeseries import TimeSeries
            ts = TimeSeries(key=self.alpha_vantage_key, output_format='pandas')
            data, meta_data = ts.get_quote_endpoint(symbol=ticker)
            return data
        except Exception as e:
            print(f"Error obteniendo datos de Alpha Vantage: {e}")
            return None
    
    def get_iex_cloud_data(self, ticker):
        if not self.iex_cloud_key:
            return None
        try:
            url = f"https://cloud.iexapis.com/stable/stock/{ticker}/quote"
            params = {'token': self.iex_cloud_key}
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                return response.json()
            else:
                return None
        except Exception as e:
            print(f"Error obteniendo datos de IEX Cloud: {e}")
            return None
    
    def get_fred_data(self, series_id):
        if not self.fred_key:
            return None
        try:
            import pandas_datareader.data as web
            df = web.DataReader(series_id, 'fred', start='2020-01-01')
            return df
        except Exception as e:
            print(f"Error obteniendo datos de FRED: {e}")
            return None