# -*- coding: utf-8 -*-
"""
02_clean.py —— 数据清洗、格式转换与多表对齐
==============================================
输入：data/raw/retail_monthly.csv、data/raw/cpi_monthly.csv（01 落盘的原始数据）
处理：
    1) 月份解析：'2026年09月份' -> datetime（月频）
    2) 缺失值：线性插值补齐并记录 month_missing 标记（可审计）
    3) 异常值：IQR 法标记 flag_outlier（保留原始值，业务解释用）
    4) 重复去除：按月份去重，保留唯一记录
    5) 数值统一：去千分位/百分号，转 float
    6) 多表对齐：以零售主表为基准，按月份左连接 CPI 同比
    7) 派生字段：12 月移动平均、年份、月份序号
    8) 补充表：分商品类别明细（Faker，固定随机种子 2026，标注 synthetic）
输出：
    data/clean/retail_cpi_clean.csv      零售—CPI 月度对齐主表（事实表）
    data/clean/category_retail_clean.csv 分商品类别补充表（维度扩展表，synthetic）
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"

# 分商品类别（限额以上单位商品零售常见分类，用于结构分析演示）
CATEGORIES = [
    "粮油食品", "饮料烟酒", "服装鞋帽针纺织品", "化妆品", "金银珠宝",
    "日用品", "体育娱乐用品", "书报杂志", "家用电器和音像器材", "中西药品",
    "文化办公用品", "家具", "通讯器材", "石油及制品", "汽车", "建筑及装潢材料",
]
# 各类别零售额基准量级（亿元/月，仅用于 synthetic 演示，非官方数值）
CATEGORY_BASE = {
    "汽车": 4200, "石油及制品": 2000, "粮油食品": 1500, "家用电器和音像器材": 900,
    "服装鞋帽针纺织品": 1200, "通讯器材": 600, "中西药品": 550, "日用品": 650,
    "金银珠宝": 300, "饮料烟酒": 450, "文化办公用品": 350, "家具": 160,
    "化妆品": 380, "体育娱乐用品": 120, "书报杂志": 80, "建筑及装潢材料": 180,
}
SYNTHETIC_MONTHS = 33  # 2024-01 ~ 2026-09，共 33 个月


# ---------------------------- 通用工具函数 ----------------------------
def parse_month(value):
    """'2026年09月份' / '2026-09' / datetime 统一解析为月初 Timestamp。"""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return pd.NaT
    if isinstance(value, pd.Timestamp):
        return value.normalize()
    s = str(value).strip()
    m = re.search(r"(\d{4})\D+(\d{1,2})", s)
    if m:
        return pd.Timestamp(int(m.group(1)), int(m.group(2)), 1)
    return pd.to_datetime(s, errors="coerce")


def to_number(value):
    """去除千分位/百分号/汉字单位，转 float。"""
    if isinstance(value, (int, float, np.number)):
        return float(value)
    s = str(value).strip().replace(",", "").replace("，", "").replace("%", "").replace("％", "")
    s = re.sub(r"[^\d.\-]", "", s)
    try:
        return float(s)
    except ValueError:
        return np.nan


def find_col(df, *keywords, exclude=()):
    """按关键字模糊匹配列名，返回第一个匹配列名；无则 None。"""
    for c in df.columns:
        cl = str(c)
        if all(k in cl for k in keywords) and not any(e in cl for e in exclude):
            return c
    return None


# ---------------------------- 主表清洗 ----------------------------
def clean_retail() -> pd.DataFrame:
    raw = pd.read_csv(RAW / "retail_monthly.csv", encoding="utf-8-sig")
    month_col = find_col(raw, "月份") or find_col(raw, "月") or raw.columns[0]
    col_retail = (find_col(raw, "零售", "当月", exclude=("同比", "环比", "累计"))
                  or find_col(raw, "当月", exclude=("同比", "环比", "累计")))
    col_yoy = (find_col(raw, "零售", "同比", exclude=("累计",))
               or find_col(raw, "同比增长", exclude=("累计",)))
    col_mom = find_col(raw, "零售", "环比") or find_col(raw, "环比增长")
    col_cum = (find_col(raw, "零售", "累计", exclude=("同比",))
               or find_col(raw, "累计", exclude=("同比",)))
    col_cum_yoy = (find_col(raw, "零售", "累计", "同比")
                   or find_col(raw, "累计", "同比增长"))

    df = pd.DataFrame()
    df["month"] = raw[month_col].apply(parse_month)
    df["retail"] = raw[col_retail].apply(to_number) if col_retail else np.nan
    df["retail_yoy"] = raw[col_yoy].apply(to_number) if col_yoy else np.nan
    df["retail_mom"] = raw[col_mom].apply(to_number) if col_mom else np.nan
    df["retail_cum"] = raw[col_cum].apply(to_number) if col_cum else np.nan
    df["retail_cum_yoy"] = raw[col_cum_yoy].apply(to_number) if col_cum_yoy else np.nan

    df = df.dropna(subset=["month"]).drop_duplicates(subset=["month"]).sort_values("month").reset_index(drop=True)

    # 缺失值：线性插值 + 标记（保留可审计性）
    df["month_missing"] = df["retail"].isna().astype(int)
    df["retail"] = df["retail"].interpolate(method="linear")
    df["retail_yoy"] = df["retail_yoy"].interpolate(method="linear")
    df["retail_mom"] = df["retail_mom"].interpolate(method="linear")
    df["retail_cum"] = df["retail_cum"].interpolate(method="linear")
    df["retail_cum_yoy"] = df["retail_cum_yoy"].interpolate(method="linear")

    # 异常值：IQR 标记（仅标记，不做删除，符合业务平滑预期）
    q1, q3 = df["retail"].quantile([0.25, 0.75])
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    df["flag_outlier"] = ((df["retail"] < lo) | (df["retail"] > hi)).astype(int)

    # 派生字段
    df["ma12"] = df["retail"].rolling(12, center=True).mean()
    df["year"] = df["month"].dt.year
    df["month_no"] = df["month"].dt.month
    print(f"[02] 零售主表清洗完成：{len(df)} 行（插值 {int(df['month_missing'].sum())} 处，异常 {int(df['flag_outlier'].sum())} 处）")
    return df


def clean_cpi() -> pd.DataFrame:
    raw = pd.read_csv(RAW / "cpi_monthly.csv", encoding="utf-8-sig")
    month_col = find_col(raw, "月份") or find_col(raw, "月") or raw.columns[0]
    col_yoy = (find_col(raw, "全国", "同比") or find_col(raw, "同比") or find_col(raw, "居民", "同比"))
    df = pd.DataFrame()
    df["month"] = raw[month_col].apply(parse_month)
    df["cpi_yoy"] = raw[col_yoy].apply(to_number) if col_yoy else np.nan
    df = df.dropna(subset=["month"]).drop_duplicates(subset=["month"]).sort_values("month").reset_index(drop=True)
    print(f"[02] CPI 清洗完成：{len(df)} 行")
    return df


# ---------------------------- 补充表生成（synthetic） ----------------------------
def gen_category_retail() -> pd.DataFrame:
    """分商品类别明细（synthetic，仅演示）。固定随机种子保证可复现。"""
    from faker import Faker

    fake = Faker("zh_CN")
    Faker.seed(2026)  # 固定随机种子，保证可复现
    months = pd.date_range("2024-01-01", periods=SYNTHETIC_MONTHS, freq="MS")
    rows = []
    for cat in CATEGORIES:
        base = CATEGORY_BASE[cat]
        for i, m in enumerate(months):
            # 温和上行趋势 + 年度季节波动 + 噪声
            trend = 1 + 0.006 * i
            season = 1 + 0.15 * np.sin(2 * np.pi * (i % 12) / 12)
            noise = fake.random.uniform(-0.08, 0.08)
            retail = base * trend * season * (1 + noise)
            yoy = (0.06 * trend + (season - 1) * 0.3 + fake.random.uniform(-0.05, 0.05)) * 100
            rows.append({"category": cat, "month": m, "retail": round(retail, 2),
                         "retail_yoy": round(yoy, 2), "source": "synthetic"})
    df = pd.DataFrame(rows)
    print(f"[02] 补充明细表生成完成：{len(df)} 行（synthetic）")
    return df


def main() -> None:
    CLEAN.mkdir(parents=True, exist_ok=True)
    retail = clean_retail()
    cpi = clean_cpi()
    # 多表对齐：以零售主表为基准左连接 CPI 同比
    main = retail.merge(cpi[["month", "cpi_yoy"]], on="month", how="left").sort_values("month")
    main.to_csv(CLEAN / "retail_cpi_clean.csv", index=False, encoding="utf-8-sig")

    category = gen_category_retail()
    category.to_csv(CLEAN / "category_retail_clean.csv", index=False, encoding="utf-8-sig")
    print("[02] 数据清洗完成：data/clean/retail_cpi_clean.csv、category_retail_clean.csv")


if __name__ == "__main__":
    main()
