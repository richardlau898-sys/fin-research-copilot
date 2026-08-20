"""
VectorizedBacktest: Fast, vectorized quantitative strategy simulation.
"""

from typing import Dict, Any
import numpy as np
import pandas as pd
from .indicators import FinancialIndicators


class VectorizedBacktest:
    """
    High-speed vectorized backtesting engine for quantitative rules and factor strategies.
    """

    @staticmethod
    def dual_moving_average_strategy(
        df: pd.DataFrame,
        fast_window: int = 10,
        slow_window: int = 30,
        fee_rate: float = 0.0005,
    ) -> Dict[str, Any]:
        """
        Backtest a Dual Moving Average Golden-Cross / Death-Cross Strategy.
        - Fast MA > Slow MA -> Long (Position = 1)
        - Fast MA <= Slow MA -> Cash (Position = 0)
        """
        if df.empty or len(df) < slow_window:
            return {"error": "Insufficient data points for backtesting."}

        data = df.copy()
        data["fast_ma"] = data["close"].rolling(fast_window).mean()
        data["slow_ma"] = data["close"].rolling(slow_window).mean()

        # Generate Signal: 1 when fast > slow, 0 otherwise
        data["signal"] = np.where(data["fast_ma"] > data["slow_ma"], 1, 0)
        # Shift signal by 1 day to prevent look-ahead bias (trade on next day close)
        data["position"] = data["signal"].shift(1).fillna(0)

        # Calculate Returns
        data["asset_return"] = data["close"].pct_change().fillna(0)
        
        # Transaction costs: apply fee when position changes
        data["trade_occurred"] = data["position"].diff().abs().fillna(0)
        data["strategy_return"] = (data["position"] * data["asset_return"]) - (data["trade_occurred"] * fee_rate)

        # Cumulative Returns
        data["asset_cum"] = (1 + data["asset_return"]).cumprod()
        data["strategy_cum"] = (1 + data["strategy_return"]).cumprod()

        # Compute Metrics
        strategy_metrics = FinancialIndicators.compute_performance_metrics(data["strategy_return"])
        benchmark_metrics = FinancialIndicators.compute_performance_metrics(data["asset_return"])

        return {
            "strategy_name": f"Dual MA ({fast_window}/{slow_window})",
            "strategy_metrics": strategy_metrics,
            "benchmark_metrics": benchmark_metrics,
            "total_trades": int(data["trade_occurred"].sum()),
            "history": data[["date", "close", "fast_ma", "slow_ma", "position", "strategy_cum", "asset_cum"]],
        }

    @staticmethod
    def rsi_mean_reversion_strategy(
        df: pd.DataFrame,
        oversold: float = 30.0,
        overbought: float = 70.0,
        rsi_window: int = 14,
        fee_rate: float = 0.0005,
    ) -> Dict[str, Any]:
        """
        Backtest RSI Mean-Reversion Strategy:
        - Buy when RSI drops below oversold (e.g. 30)
        - Sell when RSI rises above overbought (e.g. 70)
        """
        if df.empty or len(df) < rsi_window:
            return {"error": "Insufficient data points for backtesting."}

        data = df.copy()
        delta = data["close"].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=rsi_window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=rsi_window).mean()
        rs = gain / (loss + 1e-9)
        data["rsi"] = 100 - (100 / (1 + rs))

        # Position tracking
        positions = np.zeros(len(data))
        current_pos = 0
        for i in range(1, len(data)):
            rsi_val = data["rsi"].iloc[i - 1]
            if not np.isnan(rsi_val):
                if rsi_val < oversold:
                    current_pos = 1
                elif rsi_val > overbought:
                    current_pos = 0
            positions[i] = current_pos

        data["position"] = positions
        data["asset_return"] = data["close"].pct_change().fillna(0)
        data["trade_occurred"] = data["position"].diff().abs().fillna(0)
        data["strategy_return"] = (data["position"] * data["asset_return"]) - (data["trade_occurred"] * fee_rate)

        data["asset_cum"] = (1 + data["asset_return"]).cumprod()
        data["strategy_cum"] = (1 + data["strategy_return"]).cumprod()

        strategy_metrics = FinancialIndicators.compute_performance_metrics(data["strategy_return"])
        benchmark_metrics = FinancialIndicators.compute_performance_metrics(data["asset_return"])

        return {
            "strategy_name": f"RSI Mean Reversion ({oversold}/{overbought})",
            "strategy_metrics": strategy_metrics,
            "benchmark_metrics": benchmark_metrics,
            "total_trades": int(data["trade_occurred"].sum()),
            "history": data[["date", "close", "rsi", "position", "strategy_cum", "asset_cum"]],
        }
