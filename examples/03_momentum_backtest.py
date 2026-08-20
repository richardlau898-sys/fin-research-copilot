"""
Example 3: Vectorized Quantitative Strategy Backtesting
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent / "src"))

from fin_copilot import DataFetcher, VectorizedBacktest

def main():
    print("=== 量化回测: 纳斯达克 100 ETF (QQQ) 双均线策略 ===")
    df_qqq = DataFetcher.get_us_stock(symbol="QQQ", period="3y")
    if not df_qqq.empty:
        res = VectorizedBacktest.dual_moving_average_strategy(df_qqq, fast_window=10, slow_window=50)
        print("策略名称:", res["strategy_name"])
        print("\n策略绩效指标:")
        for k, v in res["strategy_metrics"].items():
            print(f"  {k}: {v:.4f}" if isinstance(v, float) else f"  {k}: {v}")

        print("\n基准持有绩效指标:")
        for k, v in res["benchmark_metrics"].items():
            print(f"  {k}: {v:.4f}" if isinstance(v, float) else f"  {k}: {v}")

if __name__ == "__main__":
    main()
