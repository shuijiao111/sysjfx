# -*- coding: utf-8 -*-
"""
05_dashboard.py —— Streamlit + Plotly 交互式商业数据分析大屏
============================================================
九个组件：
    1. KPI 指标卡 × 4（最新当月零售额、同比、环比、CPI 同比）
    2. 时间范围筛选器（侧边栏，联动驱动下方图表）
    3. 零售总额趋势图（含 12 月移动平均）
    4. 零售同比增速柱状图
    5. 零售 vs CPI 双轴折线图
    6. SARIMA 未来 12 个月预测区间图
    7. 商品类别结构环形图
    8. 波士顿矩阵散点图（增速 × 占比）
    9. 数据明细表

运行：
    streamlit run scripts/05_dashboard.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean"
TABLES = ROOT / "outputs" / "tables"

# 统一配色（与静态图表一致）
C_BLUE = "#2f6fb2"
C_GREEN = "#7a9d57"
C_ORANGE = "#d9844a"
C_RED = "#b5544f"

st.set_page_config(page_title="中国消费品市场商业数据分析大屏", layout="wide")
st.title("中国消费品市场商业数据分析大屏")
st.caption("数据源：国家统计局（AKShare 白名单接口获取）；分商品类别数据为 synthetic 演示数据")


@st.cache_data(show_spinner=False)
def load_data() -> dict:
    """读取清洗后主表与补充表、预测结果表。"""
    main = pd.read_csv(CLEAN / "retail_cpi_clean.csv", parse_dates=["month"])
    cat = pd.read_csv(CLEAN / "category_retail_clean.csv", parse_dates=["month"])
    forecast = pd.read_csv(TABLES / "m3_sarima_forecast.csv", parse_dates=["month"])
    return {"main": main, "cat": cat, "forecast": forecast}


data = load_data()
main, cat, forecast = data["main"], data["cat"], data["forecast"]

# ---------------- 组件 2：时间范围筛选器（侧边栏，联动） ----------------
min_year, max_year = int(main["year"].min()), int(main["year"].max())
rng = st.sidebar.slider(
    "选择时间范围（年）",
    min_value=min_year,
    max_value=max_year,
    value=(max_year - 5, max_year),
)
sub = main[(main["year"] >= rng[0]) & (main["year"] <= rng[1])]

# ---------------- 组件 1：KPI 指标卡 × 4 ----------------
last = main.sort_values("month").iloc[-1]
c1, c2, c3, c4 = st.columns(4)
c1.metric("最新当月零售额", f"{last['retail']:,.0f} 亿元", f"同比 {last['retail_yoy']:+.2f}%")
c2.metric("环比增长", f"{last['retail_mom']:+.2f}%")
c3.metric("累计零售额", f"{last['retail_cum']:,.0f} 亿元", f"累计同比 {last['retail_cum_yoy']:+.2f}%")
c4.metric("CPI 同比", f"{last['cpi_yoy']:+.2f}%")

st.markdown("---")

# ---------------- 组件 3：零售总额趋势图（含 12 月移动平均） ----------------
st.subheader("零售总额月度趋势")
fig_trend = go.Figure()
fig_trend.add_trace(go.Scatter(x=sub["month"], y=sub["retail"], mode="lines",
                               name="当月零售额(亿元)", line=dict(color=C_BLUE, width=1.5)))
fig_trend.add_trace(go.Scatter(x=sub["month"], y=sub["ma12"], mode="lines",
                               name="12月移动平均", line=dict(color=C_GREEN, width=2.5)))
fig_trend.update_layout(height=380, margin=dict(l=40, r=20, t=20, b=30),
                        legend=dict(orientation="h", yanchor="bottom", y=1.02))
st.plotly_chart(fig_trend, use_container_width=True)

# ---------------- 组件 4：同比增速柱状图 ----------------
st.subheader("零售总额月度同比增速")
fig_yoy = go.Figure(go.Bar(
    x=sub["month"], y=sub["retail_yoy"],
    marker_color=np.where(sub["retail_yoy"] >= 0, C_BLUE, C_RED),
    name="同比增速(%)",
))
fig_yoy.update_layout(height=340, margin=dict(l=40, r=20, t=20, b=30))
st.plotly_chart(fig_yoy, use_container_width=True)

# ---------------- 组件 5：零售 vs CPI 双轴折线 ----------------
st.subheader("零售同比 vs CPI 同比（双轴）")
fig_dual = make_subplots(specs=[[{"secondary_y": True}]])
fig_dual.add_trace(go.Scatter(x=sub["month"], y=sub["retail_yoy"], name="零售同比(%)",
                              line=dict(color=C_BLUE, width=1.5)), secondary_y=False)
fig_dual.add_trace(go.Scatter(x=sub["month"], y=sub["cpi_yoy"], name="CPI 同比(%)",
                              line=dict(color=C_ORANGE, width=1.5)), secondary_y=True)
fig_dual.update_layout(height=360, margin=dict(l=40, r=40, t=20, b=30),
                       legend=dict(orientation="h", yanchor="bottom", y=1.02))
st.plotly_chart(fig_dual, use_container_width=True)

# ---------------- 组件 6：SARIMA 预测区间图 ----------------
st.subheader("SARIMA 未来 12 个月预测（含 95% 置信区间）")
last_hist = main.sort_values("month").iloc[-24:]
fig_fc = go.Figure()
fig_fc.add_trace(go.Scatter(x=last_hist["month"], y=last_hist["retail"], mode="lines",
                            name="历史实际", line=dict(color=C_BLUE, width=1.5)))
fig_fc.add_trace(go.Scatter(x=forecast["month"], y=forecast["forecast"], mode="lines+markers",
                            name="点预测", line=dict(color=C_GREEN, width=2)))
fig_fc.add_trace(go.Scatter(x=forecast["month"], y=forecast["ci_lower"], mode="lines",
                            name="95% 下界", line=dict(color=C_ORANGE, dash="dot")))
fig_fc.add_trace(go.Scatter(x=forecast["month"], y=forecast["ci_upper"], mode="lines",
                            name="95% 上界", line=dict(color=C_ORANGE, dash="dot"),
                            fill="tonexty", fillcolor="rgba(217,132,74,0.15)"))
fig_fc.update_layout(height=380, margin=dict(l=40, r=20, t=20, b=30),
                     legend=dict(orientation="h", yanchor="bottom", y=1.02))
st.plotly_chart(fig_fc, use_container_width=True)

# ---------------- 组件 7：商品类别结构环形图 ----------------
st.subheader("商品类别零售结构占比（synthetic 演示数据）")
latest_cat = cat[cat["month"] == cat["month"].max()].sort_values("retail", ascending=False)
fig_pie = go.Figure(go.Pie(
    labels=latest_cat["category"], values=latest_cat["retail"], hole=0.55,
    textinfo="label+percent",
))
fig_pie.update_layout(height=400, margin=dict(l=20, r=20, t=20, b=20))
st.plotly_chart(fig_pie, use_container_width=True)

# ---------------- 组件 8：波士顿矩阵散点图（增速 × 占比） ----------------
st.subheader("商品类别波士顿矩阵（增速 × 占比）")
agg = (cat.groupby("category")
       .agg(share=("retail", lambda s: s.sum()),
            growth=("retail_yoy", "mean"))
       .reset_index())
total = agg["share"].sum()
agg["share_pct"] = agg["share"] / total * 100
share_mid = agg["share_pct"].median()
growth_mid = agg["growth"].median()

fig_bcg = go.Figure()
for _, row in agg.iterrows():
    fig_bcg.add_trace(go.Scatter(
        x=[row["share_pct"]], y=[row["growth"]], mode="markers+text",
        text=[row["category"]], textposition="top center",
        marker=dict(size=max(10, row["share_pct"] * 2), color=C_BLUE, opacity=0.75),
        name=row["category"],
    ))
fig_bcg.add_hline(y=growth_mid, line_dash="dash", line_color="gray")
fig_bcg.add_vline(x=share_mid, line_dash="dash", line_color="gray")
fig_bcg.update_layout(height=420, showlegend=False,
                      xaxis_title="结构占比(%)", yaxis_title="平均同比增速(%)",
                      margin=dict(l=40, r=20, t=20, b=30))
st.plotly_chart(fig_bcg, use_container_width=True)

# ---------------- 组件 9：数据明细表 ----------------
st.subheader("数据明细")
show_cols = ["month", "retail", "retail_yoy", "retail_mom", "retail_cum", "cpi_yoy"]
st.dataframe(
    sub[show_cols].sort_values("month", ascending=False)
    .rename(columns={
        "month": "月份", "retail": "当月零售额(亿元)", "retail_yoy": "同比(%)",
        "retail_mom": "环比(%)", "retail_cum": "累计零售额(亿元)", "cpi_yoy": "CPI同比(%)",
    }),
    use_container_width=True,
    hide_index=True,
)
