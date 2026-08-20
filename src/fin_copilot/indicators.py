"""
FinancialIndicators: Quantitative indicators, risk metrics, and technical signals.
"""

from typing import Dict, Any
import numpy as np
import pandas as pd


class FinancialIndicators:
    """
    Computes key quantitative metrics, technical indicators, and portfolio risk measures.
    """

    @staticmethod
    def add_technical_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """
        Add MA (5, 20, 60), RSI(14), MACD, and Bollinger Bands to a price DataFrame.
        Expected column: 'close'
        """
        if df.empty or "close" not in df.columns:
            return df

        data = df.copy()

        # Moving Averages
        data["ma5"] = data["close"].rolling(window=5).mean()
        data["ma20"] = data["close"].rolling(window=20).mean()
        data["ma60"] = data["close"].rolling(window=60).mean()

        # Exponential Moving Averages
        data["ema12"] = data["close"].ewm(span=12, adjust=False).mean()
        data["ema26"] = data["close"].ewm(span=26, adjust=False).mean()

        # MACD
        data["macd_dif"] = data["ema12"] - data["ema26"]
        data["macd_dea"] = data["macd_dif"].ewm(span=9, adjust=False).mean()
        data["macd_hist"] = (data["macd_dif"] - data["macd_dea"]) * 2

        # RSI (14 days)
        delta = data["close"].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / (loss + 1e-9)
        data["rsi14"] = 100 - (100 / (1 + rs))

        # Bollinger Bands (20 periods, 2 std dev)
        rolling_std = data["close"].rolling(window=20).std()
        data["boll_mid"] = data["ma20"]
        data["boll_up"] = data["boll_mid"] + 2 * rolling_std
        data["boll_low"] = data["boll_mid"] - 2 * rolling_std

        # Daily Returns & Cumulative Returns
        data["daily_return"] = data["close"].pct_change()
        data["cumulative_return"] = (1 + data["daily_return"]).cumprod() - 1

        return data

    @staticmethod
    def compute_performance_metrics(returns: pd.Series, risk_free_rate: float = 0.02) -> Dict[str, Any]:
        """
        Compute quantitative risk & performance statistics given a daily returns series.
        """
        clean_returns = returns.dropna()
        if len(clean_returns) < 2:
            return {}

        total_return = (1 + clean_returns).prod() - 1
        n_days = len(clean_returns)
        annualized_return = (1 + total_return) ** (252 / n_days) - 1 if n_days > 0 else 0
        annualized_volatility = clean_returns.std() * np.sqrt(252)

        # Sharpe Ratio
        excess_return = annualized_return - risk_free_rate
        sharpe_ratio = excess_return / (annualized_volatility + 1e-9)

        # Max Drawdown
        cum_returns = (1 + clean_returns).cumprod()
        running_max = cum_returns.cummax()
        drawdowns = (cum_returns - running_max) / running_max
        max_drawdown = drawdowns.min()

        # Win Rate
        win_rate = (clean_returns > 0).mean()

        return {
            "total_return": float(total_return),
            "annualized_return": float(annualized_return),
            "annualized_volatility": float(annualized_volatility),
            "sharpe_ratio": float(sharpe_ratio),
            "max_drawdown": float(max_drawdown),
            "win_rate": float(win_rate),
            "trading_days": int(n_days),
        }
