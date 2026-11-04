# -*- coding: utf-8 -*-
"""
03_analysis.py —— 商业分析模型计算
======================================
基于清洗后主表与补充表，计算六种商业分析模型并落盘结果表：

    模型1 趋势与对比        -> outputs/tables/m1_trend_summary.csv
    模型2 季节性分解(STL)   -> outputs/tables/m2_seasonal_decomp.csv / m2_seasonal_factors.csv
    模型3 SARIMA 预测       -> outputs/tables/m3_sarima_forecast.csv / m4_backtest.csv / m4_backtest_metrics.csv
    模型4 关联回归          -> outputs/tables/m5_corr_reg.csv
    模型5 帕累托/ABC        -> outputs/tables/m6_abc_bcg.csv
    模型6 波士顿矩阵        -> outputs/tables/m6_abc_bcg.csv（同上，含 quadrant）
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean"
TABLES = ROOT / "outputs" / "tables"


# ---------------------------- 模型 1：趋势与对比 ----------------------------
def model_trend(main: pd.DataFrame) -> pd.DataFrame:
    last = main.sort_values("month").iloc[-1]
    summary = pd.DataFrame([
        {"指标": "最新月份", "数值": str(last["month"].date()), "说明": "数据截止"},
        {"指标": "当月零售额(亿元)", "数值": round(float(last["retail"]), 2), "说明": "当月"},
        {"指标": "同比增长(%)", "数值": round(float(last["retail_yoy"]), 2), "说明": "同比"},
        {"指标": "环比增长(%)", "数值": round(float(last["retail_mom"]), 2), "说明": "环比"},
        {"指标": "累计零售额(亿元)", "数值": round(float(last["retail_cum"]), 2), "说明": "累计"},
        {"指标": "累计同比增长(%)", "数值": round(float(last["retail_cum_yoy"]), 2), "说明": "累计同比"},
        {"指标": "峰值零售额(亿元)", "数值": round(float(main["retail"].max()), 2), "说明": "历史峰值"},
        {"指标": "平均零售额(亿元)", "数值": round(float(main["retail"].mean()), 2), "说明": "均值"},
    ])
    summary.to_csv(TABLES / "m1_trend_summary.csv", index=False, encoding="utf-8-sig")
    print(f"[03] 模型1 趋势与对比：最新 {last['month'].date()} 当月 {last['retail']:,.1f} 亿元")
    return summary


# ---------------------------- 模型 2：季节性分解（STL） ----------------------------
def model_seasonal(main: pd.DataFrame) -> pd.DataFrame:
    from statsmodels.tsa.seasonal import STL

    ts = main.set_index("month")["retail"].asfreq("MS").interpolate()
    res = STL(ts, period=12, seasonal=13, robust=False).fit()
    decomp = pd.DataFrame({
        "month": ts.index,
        "observed": ts.values,
        "trend": res.trend.values,
        "seasonal": res.seasonal.values,
        "resid": res.resid.values,
    })
    decomp.to_csv(TABLES / "m2_seasonal_decomp.csv", index=False, encoding="utf-8-sig")

    factor = decomp.groupby(decomp["month"].dt.month)["seasonal"].mean().reset_index()
    factor.columns = ["month_no", "seasonal_factor"]
    factor.to_csv(TABLES / "m2_seasonal_factors.csv", index=False, encoding="utf-8-sig")

    peak = factor.loc[factor["seasonal_factor"].idxmax()]
    trough = factor.loc[factor["seasonal_factor"].idxmin()]
    print(f"[03] 模型2 季节性分解：旺季 {int(peak['month_no'])} 月（{peak['seasonal_factor']:.1f}），"
          f"低谷 {int(trough['month_no'])} 月（{trough['seasonal_factor']:.1f}）")
    return decomp


# ---------------------------- 模型 3：SARIMA 预测 + 回测 ----------------------------
def model_sarima(main: pd.DataFrame) -> None:
    from statsmodels.tsa.statespace.sarimax import SARIMAX

    ts = main.set_index("month")["retail"].asfreq("MS")
    ts = ts.interpolate()  # 保证无 NaN

    # 回测：留出最近 12 个月作测试集
    train, test = ts.iloc[:-12], ts.iloc[-12:]
    fit = SARIMAX(train, order=(1, 1, 1), seasonal_order=(1, 1, 1, 12),
                  enforce_stationarity=False, enforce_invertibility=False).fit(disp=False, maxiter=200)
    pred = fit.get_forecast(steps=12)
    pred_mean = pred.predicted_mean

    mape = float(np.mean(np.abs((test.values - pred_mean.values) / test.values)) * 100)
    rmse = float(np.sqrt(np.mean((test.values - pred_mean.values) ** 2)))

    backtest = pd.DataFrame({
        "month": test.index, "actual": test.values, "predicted": pred_mean.values,
    })
    backtest.to_csv(TABLES / "m4_backtest.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame([{"metric": "MAPE(%)", "value": round(mape, 2)},
                  {"metric": "RMSE(亿元)", "value": round(rmse, 2)}]).to_csv(
        TABLES / "m4_backtest_metrics.csv", index=False, encoding="utf-8-sig")

    # 全序列拟合，预测未来 12 个月并给出 95% 置信区间
    fit_full = SARIMAX(ts, order=(1, 1, 1), seasonal_order=(1, 1, 1, 12),
                       enforce_stationarity=False, enforce_invertibility=False).fit(disp=False, maxiter=200)
    fcast = fit_full.get_forecast(steps=12)
    ci = fcast.conf_int(alpha=0.05)
    forecast = pd.DataFrame({
        "month": pd.date_range(ts.index[-1] + pd.offsets.MonthBegin(1), periods=12, freq="MS"),
        "forecast": fcast.predicted_mean.values,
        "ci_lower": ci.iloc[:, 0].values,
        "ci_upper": ci.iloc[:, 1].values,
    })
    forecast.to_csv(TABLES / "m3_sarima_forecast.csv", index=False, encoding="utf-8-sig")
    print(f"[03] 模型3 SARIMA：回测 MAPE={mape:.2f}%、RMSE={rmse:.2f} 亿元，未来12个月预测已保存")


# ---------------------------- 模型 4：关联回归 ----------------------------
def model_corr(main: pd.DataFrame) -> None:
    d = main[["retail_yoy", "cpi_yoy"]].dropna()
    r, p = stats.pearsonr(d["retail_yoy"], d["cpi_yoy"])
    slope, intercept, r_value, p_value, std_err = stats.linregress(d["cpi_yoy"], d["retail_yoy"])
    pd.DataFrame([
        {"metric": "pearson_r", "value": round(float(r), 4)},
        {"metric": "p_value", "value": round(float(p), 6)},
        {"metric": "ols_slope", "value": round(float(slope), 4)},
        {"metric": "ols_intercept", "value": round(float(intercept), 4)},
        {"metric": "r_squared", "value": round(float(r_value ** 2), 4)},
    ]).to_csv(TABLES / "m5_corr_reg.csv", index=False, encoding="utf-8-sig")
    print(f"[03] 模型4 关联回归：Pearson r={r:.3f}（p={p:.3g}），OLS 斜率={slope:.4f}")


# ---------------------------- 模型 5/6：帕累托/ABC 与 波士顿矩阵 ----------------------------
def model_structure(cat: pd.DataFrame) -> None:
    agg = (cat.groupby("category")
           .agg(retail=("retail", "sum"), growth=("retail_yoy", "mean"))
           .reset_index().sort_values("retail", ascending=False))
    total = agg["retail"].sum()
    agg["share_pct"] = agg["retail"] / total * 100
    agg["cum_share"] = agg["share_pct"].cumsum()
    # ABC 分类：累计占比 <=80% A，80%-95% B，>95% C
    agg["abc_class"] = pd.cut(agg["cum_share"], bins=[-np.inf, 80, 95, np.inf],
                              labels=["A", "B", "C"], right=True)
    # 波士顿矩阵：以占比中位数、增速中位数为象限分割线
    share_mid, growth_mid = agg["share_pct"].median(), agg["growth"].median()
    def quadrant(row):
        high_g = row["growth"] >= growth_mid
        high_s = row["share_pct"] >= share_mid
        if high_g and high_s:
            return "明星"
        if high_g and not high_s:
            return "问题"
        if not high_g and high_s:
            return "金牛"
        return "瘦狗"
    agg["quadrant"] = agg.apply(quadrant, axis=1)
    agg.to_csv(TABLES / "m6_abc_bcg.csv", index=False, encoding="utf-8-sig")
    a_count = int((agg["abc_class"] == "A").sum())
    print(f"[03] 模型5/6 帕累托与波士顿矩阵：A 类 {a_count} 个品类，象限已标注")


def main() -> None:
    TABLES.mkdir(parents=True, exist_ok=True)
    main_df = pd.read_csv(CLEAN / "retail_cpi_clean.csv", parse_dates=["month"])
    cat_df = pd.read_csv(CLEAN / "category_retail_clean.csv", parse_dates=["month"])

    model_trend(main_df)
    model_seasonal(main_df)
    model_sarima(main_df)
    model_corr(main_df)
    model_structure(cat_df)
    print("[03] 全部商业分析模型计算完成。")


if __name__ == "__main__":
    main()
