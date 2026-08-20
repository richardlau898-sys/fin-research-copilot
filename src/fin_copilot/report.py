"""
ResearchReportBuilder: Generates structured investment research briefs and AI-ready prompts.
"""

from typing import Dict, Any, Optional
import pandas as pd
from datetime import datetime


class ResearchReportBuilder:
    """
    Builds structured financial research summaries in Markdown format.
    """

    @staticmethod
    def build_stock_brief(
        symbol: str,
        price_df: pd.DataFrame,
        metrics: Dict[str, Any],
        backtest_result: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Generate a comprehensive Markdown investment brief for a given asset.
        """
        if price_df.empty:
            return f"# 投资研究速报: {symbol}\n\n*暂无可用数据。*"

        latest = price_df.iloc[-1]
        first_date = price_df["date"].iloc[0].strftime("%Y-%m-%d")
        last_date = price_df["date"].iloc[-1].strftime("%Y-%m-%d")
        latest_price = latest.get("close", 0.0)
        latest_change = latest.get("pct_chg", 0.0) if "pct_chg" in latest else 0.0

        md = []
        md.append(f"# 📊 证券量化投研报告: `{symbol}`")
        md.append(f"> **生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  |  **数据区间**: {first_date} 至 {last_date}\n")

        # 1. 行情与关键技术指标
        md.append("## 1. 最新行情与技术信号")
        md.append(f"- **最新收盘价**: `{latest_price:.2f}`")
        if "pct_chg" in latest:
            md.append(f"- **当日涨跌幅**: `{latest_change:.2f}%`")
        if "rsi14" in latest:
            rsi_val = latest["rsi14"]
            rsi_status = "超买 (注意回调)" if rsi_val > 70 else ("超卖 (可能反弹)" if rsi_val < 30 else "中性区间")
            md.append(f"- **RSI (14)**: `{rsi_val:.2f}` ({rsi_status})")
        if "ma5" in latest and "ma20" in latest:
            trend = "多头排列 (MA5 > MA20)" if latest["ma5"] > latest["ma20"] else "空头整理 (MA5 <= MA20)"
            md.append(f"- **均线形态**: `{trend}` (MA5: {latest['ma5']:.2f}, MA20: {latest['ma20']:.2f})")

        md.append("")

        # 2. 统计与风险收益指标
        md.append("## 2. 标的历史风险与收益表现")
        md.append("| 指标名称 | 数值 | 说明 |")
        md.append("| :--- | :--- | :--- |")
        md.append(f"| **区间累计收益率** | `{metrics.get('total_return', 0.0)*100:.2f}%` | 考察期间整体表现 |")
        md.append(f"| **年化收益率** | `{metrics.get('annualized_return', 0.0)*100:.2f}%` | 复利折算年化 |")
        md.append(f"| **年化波动率** | `{metrics.get('annualized_volatility', 0.0)*100:.2f}%` | 资产价格波动剧烈程度 |")
        md.append(f"| **夏普比率 (Sharpe)** | `{metrics.get('sharpe_ratio', 0.0):.2f}` | 超额收益/波动风险比值 |")
        md.append(f"| **最大回撤 (MaxDD)** | `{metrics.get('max_drawdown', 0.0)*100:.2f}%` | 历史最大净值下跌幅度 |")
        md.append(f"| **日胜率 (Win Rate)** | `{metrics.get('win_rate', 0.0)*100:.2f}%` | 交易日上涨概率 |")

        md.append("")

        # 3. 策略回测对比
        if backtest_result and "strategy_metrics" in backtest_result:
            s_metrics = backtest_result["strategy_metrics"]
            strat_name = backtest_result.get("strategy_name", "量化策略")
            md.append(f"## 3. 经典量化策略回测 ({strat_name})")
            md.append(f"- **策略累计收益率**: `{s_metrics.get('total_return', 0.0)*100:.2f}%` (基准买入持有: `{metrics.get('total_return', 0.0)*100:.2f}%`)")
            md.append(f"- **策略夏普比率**: `{s_metrics.get('sharpe_ratio', 0.0):.2f}`")
            md.append(f"- **策略最大回撤**: `{s_metrics.get('max_drawdown', 0.0)*100:.2f}%`")
            md.append(f"- **总交易触发次数**: `{backtest_result.get('total_trades', 0)} 次`\n")

        # 4. LLM 投研分析 Prompt 建议
        md.append("## 4. 🤖 建议提交给 AI 大模型（LLM）的分析 Prompt")
        md.append("```text")
        md.append(f"请基于以下标的 ({symbol}) 的最新量化指标进行投资研报深度解读：")
        md.append(f"1. 价格: {latest_price:.2f}, 区间收益: {metrics.get('total_return', 0)*100:.2f}%, 最大回撤: {metrics.get('max_drawdown', 0)*100:.2f}%")
        md.append(f"2. 夏普比率: {metrics.get('sharpe_ratio', 0):.2f}, 波动率: {metrics.get('annualized_volatility', 0)*100:.2f}%")
        md.append(f"请结合当前行业周期、宏观利率环境与估值水平，给出未来 1-3 个季度的投资建议（看多/中性/看空）及风险提示。")
        md.append("```\n")

        return "\n".join(md)
