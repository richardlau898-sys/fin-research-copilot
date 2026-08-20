"""
DataFetcher: Unified financial data ingestion for A-Share, US Stocks, and Macro indicators.
"""

from typing import Optional
import pandas as pd
from datetime import datetime, timedelta


class DataFetcher:
    """
    Unified Data Fetcher supporting AkShare (China A-Shares & Macro) and yfinance (US & Global Equities).
    """

    @staticmethod
    def get_a_stock_daily(
        symbol: str = "600519",
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        adjust: str = "qfq",
    ) -> pd.DataFrame:
        """
        Fetch A-share daily candlestick bars using AkShare.
        
        :param symbol: Stock code without prefix (e.g. '600519' for Kweichow Moutai, '000001' for Ping An Bank)
        :param start_date: 'YYYYMMDD' (defaults to 1 year ago)
        :param end_date: 'YYYYMMDD' (defaults to today)
        :param adjust: 'qfq' (forward adjusted), 'hfq' (backward adjusted), or '' (none)
        :return: Cleaned pandas DataFrame with columns: ['date', 'open', 'close', 'high', 'low', 'volume', 'turnover']
        """
        try:
            import akshare as ak
        except ImportError:
            raise ImportError("Please install akshare via: pip install akshare")

        if not end_date:
            end_date = datetime.today().strftime("%Y%m%d")
        if not start_date:
            start_date = (datetime.today() - timedelta(days=365)).strftime("%Y%m%d")

        clean_symbol = symbol.replace("sh", "").replace("sz", "")
        df = ak.stock_zh_a_hist(
            symbol=clean_symbol,
            period="daily",
            start_date=start_date,
            end_date=end_date,
            adjust=adjust,
        )
        if df.empty:
            return pd.DataFrame()

        # Rename standard columns
        col_map = {
            "日期": "date",
            "开盘": "open",
            "收盘": "close",
            "最高": "high",
            "最低": "low",
            "成交量": "volume",
            "成交额": "turnover",
            "涨跌幅": "pct_chg",
            "换手率": "turnover_rate",
        }
        df = df.rename(columns=col_map)
        df["date"] = pd.to_datetime(df["date"])
        df = df.sort_values("date").reset_index(drop=True)
        return df

    @staticmethod
    def get_us_stock(
        symbol: str = "AAPL",
        period: str = "1y",
        interval: str = "1d",
    ) -> pd.DataFrame:
        """
        Fetch US / Global equities & ETF history via yfinance.

        :param symbol: Ticker symbol (e.g. 'AAPL', 'MSFT', 'NVDA', 'SPY', 'QQQ')
        :param period: '1mo', '3mo', '6mo', '1y', '2y', '5y', 'max'
        :param interval: '1d', '1wk', '1mo', '1h'
        :return: Cleaned pandas DataFrame with lowercase column names
        """
        try:
            import yfinance as yf
        except ImportError:
            raise ImportError("Please install yfinance via: pip install yfinance")

        ticker = yf.Ticker(symbol)
        df = ticker.history(period=period, interval=interval)
        if df.empty:
            return pd.DataFrame()

        df = df.reset_index()
        # Clean datetime / Date column
        date_col = "Date" if "Date" in df.columns else "Datetime"
        if date_col in df.columns:
            df["date"] = pd.to_datetime(df[date_col]).dt.tz_localize(None)
            df = df.drop(columns=[date_col])

        df.columns = [c.lower() for c in df.columns]
        return df

    @staticmethod
    def get_china_macro_pmi() -> pd.DataFrame:
        """
        Fetch China Manufacturing & Non-Manufacturing PMI time series.
        """
        try:
            import akshare as ak
            df = ak.macro_china_pmi()
            return df
        except Exception as e:
            print(f"Failed to fetch China PMI: {e}")
            return pd.DataFrame()

    @staticmethod
    def get_china_macro_cpi() -> pd.DataFrame:
        """
        Fetch China monthly Consumer Price Index (CPI) year-over-year & month-over-month.
        """
        try:
            import akshare as ak
            df = ak.macro_china_cpi_yearly()
            return df
        except Exception as e:
            print(f"Failed to fetch China CPI: {e}")
            return pd.DataFrame()

    @staticmethod
    def get_a_financial_indicators(symbol: str = "600519") -> pd.DataFrame:
        """
        Fetch key financial metrics (ROE, Net Profit Margin, Asset-Liability Ratio, EPS) for A-shares.
        """
        try:
            import akshare as ak
            clean_symbol = symbol.replace("sh", "").replace("sz", "")
            df = ak.stock_financial_abstract(symbol=clean_symbol)
            return df
        except Exception as e:
            print(f"Failed to fetch financial indicators for {symbol}: {e}")
            return pd.DataFrame()
