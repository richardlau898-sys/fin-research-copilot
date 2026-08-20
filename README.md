# 📊 Fin Research Copilot (金融研究与量化投研助手)

[![Python Version](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Data: Open Source](https://img.shields.io/badge/Data-AkShare%20%7C%20yfinance-green.svg)](https://github.com/akshare/akshare)

**Fin Research Copilot** 是一个轻量、现代化的开源金融投研与量化分析工具包。基于 **100% 免费开源数据生态**（`AkShare`、`yfinance`、`FRED` 等），支持 A 股、美股、全球 ETF、宏观经济数据的快速获取、技术指标与风险收益量化、向量化策略回测以及自动化 AI 研报生成。

---

## ✨ 核心特性

- 🆓 **全免费数据接入**：零门槛直连 A 股日线/分时（免 Token）、美股/ETF 几十年历史行情与中国宏观经济数据（PMI、CPI、社融等）。
- 📈 **量化与技术指标计算**：内置 SMA/EMA 均线、MACD、RSI、布林带（Bollinger Bands）、年化波动率、夏普比率（Sharpe Ratio）、最大回撤（Max Drawdown）等关键指标。
- ⚡ **超高速向量化策略回测**：支持双均线突破、RSI 均值回归等经典量化策略回测，自动计算胜率、交易次数与超额收益。
- 🤖 **AI 投研分析与研报生成**：一键生成结构化 Markdown 投资简报，并提供即插即用的大模型（LLM）分析 Prompt 模版。
- 🖥️ **精美终端 CLI 体验**：使用 `rich` 渲染美观的交互式终端表格与指标对比。

---

## 📁 项目目录结构

```text
fin-research-copilot/
├── src/
│   └── fin_copilot/
│       ├── __init__.py          # 模块导出
│       ├── fetcher.py           # 统一金融数据适配器 (A股/美股/宏观)
│       ├── indicators.py        # 技术指标与风险量化模块
│       ├── backtest.py          # 向量化策略回测引擎
│       ├── report.py            # Markdown 研报与 LLM 模版生成器
│       └── cli.py               # 交互式命令行工具
├── examples/
│   ├── 01_market_data_quickstart.py   # 市场数据极速上手
│   ├── 02_macro_radar.py              # 宏观经济雷达
│   └── 03_momentum_backtest.py        # 策略回测演示
├── tests/                       # 单元测试
├── pyproject.toml               # Python 打包配置
├── requirements.txt             # 项目依赖清单
├── LICENSE                      # MIT 开源协议
└── README.md                    # 项目说明文档
```

---

## 🚀 快速开始

### 1. 克隆与安装依赖

```bash
git clone https://github.com/richardlau898-sys/fin-research-copilot.git
cd fin-research-copilot

# 安装所需依赖
pip install -r requirements.txt
# 或者以开发模式安装
pip install -e .
```

### 2. 命令行 CLI 体验

#### 📊 查询单只股票或 ETF 的量化指标
```bash
# 查询 A股 贵州茅台
python -m fin_copilot.cli stock 600519 --market a

# 查询 美股 苹果 (AAPL)
python -m fin_copilot.cli stock AAPL --market us --period 1y
```

#### 🚀 运行双均线量化策略回测
```bash
# 对 QQQ 执行 10 日 / 30 日双均线回测
python -m fin_copilot.cli backtest QQQ --fast 10 --slow 30 --market us
```

#### 📝 一键生成投资研究报告
```bash
# 自动生成茅台的量化投资研报并保存为 markdown
python -m fin_copilot.cli report 600519 --market a --output moutai_report.md
```

---

## 🐍 Python 代码调用示例

```python
from fin_copilot import DataFetcher, FinancialIndicators, VectorizedBacktest

# 1. 获取 A 股数据
df = DataFetcher.get_a_stock_daily(symbol="600519")

# 2. 计算技术指标与风险数据
df_with_ind = FinancialIndicators.add_technical_indicators(df)
metrics = FinancialIndicators.compute_performance_metrics(df["daily_return"])
print(f"年化收益: {metrics['annualized_return']*100:.2f}%, 夏普比率: {metrics['sharpe_ratio']:.2f}")

# 3. 策略回测
bt_result = VectorizedBacktest.dual_moving_average_strategy(df, fast_window=5, slow_window=20)
print(f"策略总收益: {bt_result['strategy_metrics']['total_return']*100:.2f}%")
```

---

## 🗺️ 后续 Roadmap

- [ ] 集成 `Riskfolio-Lib` 现代资产组合配置（风险平价 / Black-Litterman）
- [ ] 接入 DeepSeek / OpenAI / Claude API 自动输出全量深度研报
- [ ] 支持 Streamlit / Gradio 交互式 Web 可视化 Dashboard
- [ ] 添加多因子（Alpha 101）挖掘与 IC/IR 因子评价体系

---

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源发布。欢迎提 PR 或 Issue 共同完善！
