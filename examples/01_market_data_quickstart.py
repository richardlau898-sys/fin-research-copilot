"""
Example 1: Free Financial Market Data Fetching (A-Share & US Stocks)
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent / "src"))

from fin_copilot import DataFetcher, FinancialIndicators

def main():
    print("=== 1. 获取 A 股贵州茅台 (600519) 历史数据 ===")
    df_moutai = DataFetcher.get_a_stock_daily(symbol="600519")
    if not df_moutai.empty:
        df_moutai = FinancialIndicators.add_technical_indicators(df_moutai)
        print(df_moutai[["date", "close", "ma5", "ma20", "rsi14", "daily_return"]].tail())

    print("\n=== 2. 获取美股苹果 (AAPL) 历史数据 ===")
    df_aapl = DataFetcher.get_us_stock(symbol="AAPL", period="6mo")
    if not df_aapl.empty:
        df_aapl = FinancialIndicators.add_technical_indicators(df_aapl)
        print(df_aapl[["date", "close", "ma5", "ma20", "rsi14"]].tail())

if __name__ == "__main__":
    main()
