"""
Fin Research Copilot - 金融研究与量化投研轻量开源工具包
"""

__version__ = "0.1.0"
__author__ = "Richard Lau"

from .fetcher import DataFetcher
from .indicators import FinancialIndicators
from .backtest import VectorizedBacktest
from .report import ResearchReportBuilder

__all__ = [
    "DataFetcher",
    "FinancialIndicators",
    "VectorizedBacktest",
    "ResearchReportBuilder",
]
