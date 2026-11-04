# -*- coding: utf-8 -*-
"""
04_visuals.py —— 批量生成全部静态图表（fig01 ~ fig14）
========================================================
基于清洗后数据与模型结果表，复现 14 种可视化模板：
    折线、柱状、双轴组合、双轴折线、季节性分解、季节因子、
    预测区间、回测对比、散点回归、帕累托、波士顿矩阵、环形图、热力图、箱线图。
统一配色、完整标注、dpi>=150，输出到 outputs/figures/。
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # 无界面后端，便于批量运行
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy.stats import linregress

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean"
TABLES = ROOT / "outputs" / "tables"
FIG = ROOT / "outputs" / "figures"

# 中文与负号显示（Windows 优先微软雅黑，跨平台回退）
sns.set_theme(style="whitegrid")
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# 统一配色
C_BLUE = "#2f6fb2"
C_GREEN = "#7a9d57"
C_ORANGE = "#d9844a"
C_RED = "#b5544f"


def save(fig, name: str) -> None:
    fig.savefig(FIG / name, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print(f"[04] 生成 {name}")


def load() -> tuple:
    main = pd.read_csv(CLEAN / "retail_cpi_clean.csv", parse_dates=["month"])
    cat = pd.read_csv(CLEAN / "category_retail_clean.csv", parse_dates=["month"])
    return main, cat


# ---------------------------- 图1：零售总额月度趋势 + 12月移动平均 ----------------------------
def fig01(main):
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(main["month"], main["retail"], color=C_BLUE, lw=1.2, label="当月零售额(亿元)")
    ax.plot(main["month"], main["ma12"], color=C_GREEN, lw=2, label="12月移动平均")
    ax.set_title("社会消费品零售总额月度趋势（2008-2026）")
    ax.set_xlabel("时间"); ax.set_ylabel("零售总额(亿元)"); ax.legend()
    save(fig, "fig01_retail_trend.png")


# ---------------------------- 图2：同比增速柱状图 ----------------------------
def fig02(main):
    fig, ax = plt.subplots(figsize=(11, 5))
    colors = np.where(main["retail_yoy"] >= 0, C_BLUE, C_RED)
    ax.bar(main["month"], main["retail_yoy"], color=colors, width=25)
    ax.axhline(0, color="gray", lw=0.8)
    ax.set_title("社会消费品零售总额月度同比增速")
    ax.set_xlabel("时间"); ax.set_ylabel("同比增速(%)")
    save(fig, "fig02_yoy_bar.png")


# ---------------------------- 图3：当月/累计 双轴组合图 ----------------------------
def fig03(main):
    fig, ax1 = plt.subplots(figsize=(11, 5))
    ax1.bar(main["month"], main["retail"], color=C_BLUE, alpha=0.55, width=25, label="当月(左轴)")
    ax1.set_ylabel("当月零售额(亿元)"); ax1.set_xlabel("时间")
    ax2 = ax1.twinx()
    ax2.plot(main["month"], main["retail_cum"], color=C_ORANGE, lw=2, label="累计(右轴)")
    ax2.set_ylabel("累计零售额(亿元)")
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")
    ax1.set_title("零售总额 当月与累计 双轴组合图")
    save(fig, "fig03_combo_cum.png")


# ---------------------------- 图4：零售同比 vs CPI同比 双轴折线 ----------------------------
def fig04(main):
    fig, ax1 = plt.subplots(figsize=(11, 5))
    ax1.plot(main["month"], main["retail_yoy"], color=C_BLUE, lw=1.3, label="零售同比(%)")
    ax1.set_ylabel("零售同比(%)"); ax1.set_xlabel("时间")
    ax2 = ax1.twinx()
    ax2.plot(main["month"], main["cpi_yoy"], color=C_ORANGE, lw=1.3, label="CPI同比(%)")
    ax2.set_ylabel("CPI同比(%)")
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")
    ax1.set_title("零售同比 vs CPI 同比 双轴折线")
    save(fig, "fig04_retail_cpi_dual.png")


# ---------------------------- 图5：季节性分解 ----------------------------
def fig05():
    decomp = pd.read_csv(TABLES / "m2_seasonal_decomp.csv", parse_dates=["month"])
    fig, axes = plt.subplots(4, 1, figsize=(11, 10), sharex=True)
    for ax, col, color, title in [
        (axes[0], "observed", C_BLUE, "观测值"),
        (axes[1], "trend", C_GREEN, "趋势"),
        (axes[2], "seasonal", C_ORANGE, "季节"),
        (axes[3], "resid", C_RED, "残差"),
    ]:
        ax.plot(decomp["month"], decomp[col], color=color, lw=1.2)
        ax.set_ylabel(title)
    axes[-1].set_xlabel("时间")
    axes[0].set_title("社会消费品零售总额季节性分解（STL，加法模型，周期12）")
    save(fig, "fig05_seasonal_decomp.png")


# ---------------------------- 图6：各月平均季节因子 ----------------------------
def fig06():
    factor = pd.read_csv(TABLES / "m2_seasonal_factors.csv")
    fig, ax = plt.subplots(figsize=(11, 5))
    colors = [C_GREEN if v >= 0 else C_RED for v in factor["seasonal_factor"]]
    ax.bar(factor["month_no"], factor["seasonal_factor"], color=colors)
    ax.axhline(0, color="gray", lw=0.8)
    ax.set_xticks(range(1, 13))
    ax.set_title("各月平均季节性因子（亿元）")
    ax.set_xlabel("月份"); ax.set_ylabel("季节因子(亿元)")
    save(fig, "fig06_seasonal_factor.png")


# ---------------------------- 图7：SARIMA 预测区间图 ----------------------------
def fig07(main):
    forecast = pd.read_csv(TABLES / "m3_sarima_forecast.csv", parse_dates=["month"])
    hist = main.sort_values("month").iloc[-24:]
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(hist["month"], hist["retail"], color=C_BLUE, lw=1.5, label="历史实际")
    ax.plot(forecast["month"], forecast["forecast"], color=C_GREEN, lw=2, marker="o", label="点预测")
    ax.fill_between(forecast["month"], forecast["ci_lower"], forecast["ci_upper"],
                    color=C_ORANGE, alpha=0.25, label="95% 置信区间")
    ax.set_title("SARIMA 未来12个月预测（含95%置信区间）")
    ax.set_xlabel("时间"); ax.set_ylabel("零售总额(亿元)"); ax.legend()
    save(fig, "fig07_sarima_forecast.png")


# ---------------------------- 图8：SARIMA 回测 ----------------------------
def fig08():
    backtest = pd.read_csv(TABLES / "m4_backtest.csv", parse_dates=["month"])
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(backtest["month"], backtest["actual"], color=C_BLUE, lw=1.5, marker="o", label="实际")
    ax.plot(backtest["month"], backtest["predicted"], color=C_ORANGE, lw=1.5, marker="s", label="预测")
    ax.set_title("SARIMA 回测：近12个月 预测 vs 实际")
    ax.set_xlabel("时间"); ax.set_ylabel("零售总额(亿元)"); ax.legend()
    save(fig, "fig08_backtest.png")


# ---------------------------- 图9：散点回归 ----------------------------
def fig09(main):
    d = main[["retail_yoy", "cpi_yoy"]].dropna()
    slope, intercept, r_value, _, _ = linregress(d["cpi_yoy"], d["retail_yoy"])
    xs = np.linspace(d["cpi_yoy"].min(), d["cpi_yoy"].max(), 50)
    fig, ax = plt.subplots(figsize=(8.5, 5.5))
    ax.scatter(d["cpi_yoy"], d["retail_yoy"], s=24, color=C_BLUE, alpha=0.6, label="样本")
    ax.plot(xs, intercept + slope * xs, color=C_RED, lw=2, label=f"OLS 拟合 (r={r_value:.3f})")
    ax.set_title("零售同比 vs CPI 同比 散点与回归")
    ax.set_xlabel("CPI 同比(%)"); ax.set_ylabel("零售同比(%)"); ax.legend()
    save(fig, "fig09_scatter_corr.png")


# ---------------------------- 图10：帕累托 / ABC ----------------------------
def fig10():
    abc = pd.read_csv(TABLES / "m6_abc_bcg.csv")
    fig, ax1 = plt.subplots(figsize=(11, 5))
    ax1.bar(abc["category"], abc["retail"], color=C_BLUE, alpha=0.7)
    ax1.set_ylabel("零售额合计(亿元)")
    ax1.set_xticks(range(len(abc)))
    ax1.set_xticklabels(abc["category"], rotation=60, ha="right", fontsize=8)
    ax2 = ax1.twinx()
    ax2.plot(abc["category"], abc["cum_share"], color=C_RED, marker="o", lw=2, label="累计占比(%)")
    ax2.axhline(80, color="gray", ls="--", lw=1)
    ax2.axhline(95, color="gray", ls="--", lw=1)
    ax2.set_ylabel("累计占比(%)"); ax2.set_ylim(0, 105)
    ax1.set_title("商品类别帕累托 / ABC 分析（synthetic 演示数据）")
    save(fig, "fig10_pareto.png")


# ---------------------------- 图11：波士顿矩阵 ----------------------------
def fig11():
    abc = pd.read_csv(TABLES / "m6_abc_bcg.csv")
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.scatter(abc["share_pct"], abc["growth"], s=abc["share_pct"] * 6, color=C_BLUE, alpha=0.7)
    for _, row in abc.iterrows():
        ax.annotate(row["category"], (row["share_pct"], row["growth"]), fontsize=8,
                    xytext=(3, 3), textcoords="offset points")
    ax.axhline(abc["growth"].median(), color="gray", ls="--", lw=1)
    ax.axvline(abc["share_pct"].median(), color="gray", ls="--", lw=1)
    ax.set_title("商品类别波士顿矩阵（增速 × 占比，synthetic）")
    ax.set_xlabel("结构占比(%)"); ax.set_ylabel("平均同比增速(%)")
    save(fig, "fig11_bcg.png")


# ---------------------------- 图12：结构环形图 ----------------------------
def fig12(cat):
    latest = cat[cat["month"] == cat["month"].max()].groupby("category")["retail"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.pie(latest.values, labels=latest.index, autopct="%1.1f%%", startangle=90,
           colors=plt.cm.Set3(np.linspace(0, 1, len(latest))), wedgeprops=dict(width=0.5))
    ax.set_title("商品类别零售结构占比（synthetic 演示数据）")
    save(fig, "fig12_pie_structure.png")


# ---------------------------- 图13：同比增速热力图（年×月） ----------------------------
def fig13(main):
    pivot = main.pivot_table(index="year", columns="month_no", values="retail_yoy", aggfunc="mean")
    fig, ax = plt.subplots(figsize=(12, 7))
    sns.heatmap(pivot, cmap="RdYlGn", center=0, annot=True, fmt=".1f", linewidths=0.5, ax=ax,
                cbar_kws={"label": "同比增速(%)"})
    ax.set_title("零售同比增速热力图（年份×月份，%）")
    ax.set_xlabel("月份"); ax.set_ylabel("年份")
    save(fig, "fig13_heatmap_yoy.png")


# ---------------------------- 图14：按年箱线图 ----------------------------
def fig14(main):
    fig, ax = plt.subplots(figsize=(12, 6))
    sns.boxplot(x="year", y="retail", data=main, color=C_BLUE, fliersize=2, ax=ax)
    ax.set_title("社会消费品零售总额按年分布箱线图")
    ax.set_xlabel("年份"); ax.set_ylabel("零售总额(亿元)")
    ax.tick_params(axis="x", rotation=45)
    save(fig, "fig14_box.png")


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    main, cat = load()
    fig01(main); fig02(main); fig03(main); fig04(main)
    fig05(); fig06(); fig07(main); fig08(); fig09(main)
    fig10(); fig11(); fig12(cat); fig13(main); fig14(main)
    print("[04] 全部 14 张图表生成完成。")


if __name__ == "__main__":
    main()
