"""
CLI: Interactive Terminal Interface for Fin Research Copilot.
"""

import sys
import click
from datetime import datetime, timedelta
from .fetcher import DataFetcher
from .indicators import FinancialIndicators
from .backtest import VectorizedBacktest
from .report import ResearchReportBuilder

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    console = Console()
except ImportError:
    console = None


@click.group()
def main():
    """📈 Fin Research Copilot: 现代化轻量金融投研与量化分析工具"""
    pass


@main.command()
@click.argument("symbol", default="600519")
@click.option("--market", "-m", type=click.Choice(["a", "us"], case_sensitive=False), default="a", help="市场类型: a(A股) 或 us(美股/ETF)")
@click.option("--period", "-p", default="1y", help="时间范围 (美股: 1mo/6mo/1y/5y, A股按天数折算)")
def stock(symbol: str, market: str, period: str):
    """查询单只股票/ETF的技术指标与风险收益特征"""
    if console:
        console.print(f"[bold cyan]正在获取 {symbol.upper()} ({market.upper()}) 市场数据...[/bold cyan]")
    else:
        print(f"Fetching {symbol.upper()} ({market.upper()}) data...")

    if market.lower() == "a":
        df = DataFetcher.get_a_stock_daily(symbol=symbol)
    else:
        df = DataFetcher.get_us_stock(symbol=symbol, period=period)

    if df.empty:
        if console:
            console.print(f"[bold red]❌ 未能获取到 {symbol} 的数据，请检查代码或网络。[/bold red]")
        else:
            print(f"Error: No data found for {symbol}")
        return

    df = FinancialIndicators.add_technical_indicators(df)
    metrics = FinancialIndicators.compute_performance_metrics(df["daily_return"])

    latest = df.iloc[-1]

    if console:
        table = Table(title=f"📈 {symbol.upper()} 核心投研指标概览")
        table.add_column("指标项目", style="cyan", no_wrap=True)
        table.add_column("数值", style="magenta")
        table.add_column("参考解读", style="green")

        table.add_row("最新价格", f"{latest['close']:.2f}", f"日期: {latest['date'].strftime('%Y-%m-%d')}")
        table.add_row("RSI (14)", f"{latest.get('rsi14', 0.0):.2f}", "30以下超卖，70以上超买")
        table.add_row("区间累计收益", f"{metrics.get('total_return', 0.0)*100:.2f}%", "考察期间总回报")
        table.add_row("年化收益率", f"{metrics.get('annualized_return', 0.0)*100:.2f}%", "复利年化")
        table.add_row("年化波动率", f"{metrics.get('annualized_volatility', 0.0)*100:.2f}%", "收益标准差年化")
        table.add_row("夏普比率 (Sharpe)", f"{metrics.get('sharpe_ratio', 0.0):.2f}", ">1 表现优异")
        table.add_row("最大回撤 (MaxDD)", f"{metrics.get('max_drawdown', 0.0)*100:.2f}%", "历史最大净值回撤")
        table.add_row("日上涨胜率", f"{metrics.get('win_rate', 0.0)*100:.2f}%", f"共 {metrics.get('trading_days', 0)} 个交易日")

        console.print(table)
    else:
        print(f"\n--- {symbol.upper()} 投研数据 ---")
        for k, v in metrics.items():
            print(f"{k}: {v}")


@main.command()
@click.argument("symbol", default="AAPL")
@click.option("--fast", default=10, help="快线均线周期")
@click.option("--slow", default=30, help="慢线均线周期")
@click.option("--market", "-m", default="us", help="市场类型 a 或 us")
def backtest(symbol: str, fast: int, slow: int, market: str):
    """对标的执行双均线策略回测 (Dual Moving Average)"""
    if console:
        console.print(f"[bold yellow]正在执行 {symbol} 双均线策略回测 ({fast}/{slow})...[/bold yellow]")

    if market.lower() == "a":
        df = DataFetcher.get_a_stock_daily(symbol=symbol)
    else:
        df = DataFetcher.get_us_stock(symbol=symbol, period="2y")

    if df.empty:
        print("未获取到数据。")
        return

    res = VectorizedBacktest.dual_moving_average_strategy(df, fast_window=fast, slow_window=slow)
    s_m = res["strategy_metrics"]
    b_m = res["benchmark_metrics"]

    if console:
        table = Table(title=f"🚀 策略回测结果 vs 基准持有 ({symbol.upper()})")
        table.add_column("评估维度", style="cyan")
        table.add_column("双均线量化策略", style="green")
        table.add_column("标的买入持有基准", style="yellow")

        table.add_row("累计收益率", f"{s_m.get('total_return', 0)*100:.2f}%", f"{b_m.get('total_return', 0)*100:.2f}%")
        table.add_row("年化收益率", f"{s_m.get('annualized_return', 0)*100:.2f}%", f"{b_m.get('annualized_return', 0)*100:.2f}%")
        table.add_row("夏普比率", f"{s_m.get('sharpe_ratio', 0):.2f}", f"{b_m.get('sharpe_ratio', 0):.2f}")
        table.add_row("最大回撤", f"{s_m.get('max_drawdown', 0)*100:.2f}%", f"{b_m.get('max_drawdown', 0)*100:.2f}%")
        table.add_row("交易触发次数", f"{res['total_trades']} 次", "-")
        console.print(table)
    else:
        print("策略回测完成:", res["strategy_metrics"])


@main.command()
@click.argument("symbol", default="600519")
@click.option("--output", "-o", default=None, help="导出 Markdown 研报文件路径")
@click.option("--market", "-m", default="a", help="a 或 us")
def report(symbol: str, output: str, market: str):
    """自动生成结构化投资研究报告 (Markdown)"""
    if market.lower() == "a":
        df = DataFetcher.get_a_stock_daily(symbol=symbol)
    else:
        df = DataFetcher.get_us_stock(symbol=symbol, period="1y")

    df = FinancialIndicators.add_technical_indicators(df)
    metrics = FinancialIndicators.compute_performance_metrics(df["daily_return"])
    bt = VectorizedBacktest.dual_moving_average_strategy(df)

    report_content = ResearchReportBuilder.build_stock_brief(
        symbol=symbol,
        price_df=df,
        metrics=metrics,
        backtest_result=bt,
    )

    if output:
        with open(output, "w", encoding="utf-8") as f:
            f.write(report_content)
        if console:
            console.print(f"[bold green]✔ 研报已成功保存至: {output}[/bold green]")
        else:
            print(f"Report saved to {output}")
    else:
        print("\n" + report_content)


if __name__ == "__main__":
    main()
