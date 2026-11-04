# -*- coding: utf-8 -*-
"""
01_load_save.py —— 合规数据获取与原始数据落盘
================================================
数据源：中华人民共和国国家统计局（官网 https://www.stats.gov.cn /
        数据门户 https://data.stats.gov.cn）

获取方式：社区维护的 Python 数据接口库 AKShare（白名单方式，非爬虫）。
         AKShare 内部调用国家统计局官方数据接口，不涉及浏览器抓取、
         模拟登录或网页解析，符合课程数据合规获取要求。

输出（自动落盘）：
    data/raw/retail_monthly.csv   社会消费品零售总额（月度，原始字段）
    data/raw/cpi_monthly.csv      居民消费价格指数 CPI（月度，原始字段）
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"


def load_retail() -> pd.DataFrame:
    """获取社会消费品零售总额（月度，亿元）并落盘原始 CSV。"""
    import akshare as ak

    df = ak.macro_china_consumer_goods_retail()
    out = RAW_DIR / "retail_monthly.csv"
    df.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"[01] 零售总额原始数据：{len(df)} 行 -> {out.relative_to(ROOT)}")
    return df


def load_cpi() -> pd.DataFrame:
    """获取居民消费价格指数 CPI（月度）并落盘原始 CSV。"""
    import akshare as ak

    df = ak.macro_china_cpi()
    out = RAW_DIR / "cpi_monthly.csv"
    df.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"[01] CPI 原始数据：{len(df)} 行 -> {out.relative_to(ROOT)}")
    return df


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    load_retail()
    load_cpi()
    print("[01] 数据获取完成。")


if __name__ == "__main__":
    main()
