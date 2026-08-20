"""
Example 2: Macroeconomic Radar (PMI, CPI, etc.)
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent / "src"))

from fin_copilot import DataFetcher

def main():
    print("=== 宏观经济雷达: 中国制造业 PMI 数据 ===")
    df_pmi = DataFetcher.get_china_macro_pmi()
    if not df_pmi.empty:
        print(df_pmi.head(10))

if __name__ == "__main__":
    main()
