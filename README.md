# 中国消费品市场商业数据分析（基于国家统计局数据）

> 仓库地址：https://github.com/shuijiao111/sysjfx （公开仓库）
> 克隆复现：`git clone https://github.com/shuijiao111/sysjfx.git`

基于**国家统计局**公开数据，对中国消费品市场（社会消费品零售总额、居民消费价格指数 CPI）进行从“数据获取 → 清洗治理 → 商业分析模型 → 可视化与大屏 → 商业洞察”的端到端商业数据分析项目，作为《商业数据分析》期末大作业成果。

## 一、项目简介

- 主题：中国消费品市场景气与结构分析
- 数据源：国家统计局（通过官方/社区维护的 Python 数据接口库 `akshare` 获取，其数据源为国家统计局官方 API）
- 主表：社会消费品零售总额（月度，2008-01 至 2026-09，210 条）
- 辅助表：居民消费价格指数 CPI（月度，全国/城市/农村，225 条）
- 补充表：分商品类别零售明细（16 类 × 33 个月，528 条，**由 Faker 按给定 Schema 补充生成，标注 `source=synthetic`，非官方公布数值**，仅用于结构/波士顿矩阵演示）

## 二、数据来源与合规声明

| 项目 | 内容 |
|---|---|
| 数据源名称 | 国家统计局 |
| 官网 URL | https://www.stats.gov.cn / https://data.stats.gov.cn |
| 获取方式 | 白名单方式：社区维护的 Python 数据接口库 `akshare`（内部调用国家统计局官方 API），非爬虫 |
| 获取日期 | 2026-11-04 |
| 授权/License | 国家统计局公开统计数据，官方发布、公开可下载 |

> 合规说明：本项目未使用任何爬虫技术（无 Scrapy/Selenium/requests+网页解析/模拟登录）。分商品类别补充数据由 Faker 生成并在论文与数据文件中单独标注。

## 三、数据规模

- 主表（月度零售+CPI）记录数：210 条（2008-01 ~ 2026-09）
- 补充明细表记录数：528 条（标注 synthetic）
- 数据清洗：缺失值线性插值（2026-02 当月单月值）、异常值 IQR 标记、重复去除、日期/类型统一、多表按月度对齐
- 可导出复用：`data/clean/` 下提供 CSV

## 四、商业分析模型（>=3 种）

1. **趋势与对比**：同比/环比 + 12 月移动平均
2. **季节性分解**：STL（加法模型，周期 12）
3. **预测模型**：SARIMA(1,1,1)(1,1,1,12)，含 95% 置信区间，回测 MAPE=5.69%、RMSE=3007 亿元
4. **关联分析**：零售同比 vs CPI 同比（Pearson r=0.378，OLS 回归）
5. **结构与价值**：帕累托 / ABC 分类（补充演示数据）
6. **波士顿矩阵**：增速 × 占比四象限（补充演示数据）

## 五、可视化与大屏（>=10 张图 / >=6 组件大屏）

- 静态图表 14 张：`outputs/figures/fig01_retail_trend.png` ~ `fig14_box.png`（折线、柱状、组合双轴、季节性分解、预测区间、散点回归、帕累托、波士顿矩阵、环形图、热力图、箱线图等，Matplotlib/Seaborn，dpi>=150）
- 交互大屏：`scripts/05_dashboard.py`（Streamlit + Plotly，组件：KPI 卡 ×4、时间范围筛选器、趋势图、同比柱状、双轴图、预测区间图、结构环形图、波士顿矩阵、明细表，筛选联动）
- 全 Python 实现，未使用 Power BI/Tableau/FineBI

## 六、复现步骤

```bash
pip install -r requirements.txt
python run_all.py                      # 数据获取->清洗->模型->图表
streamlit run scripts/05_dashboard.py  # 交互大屏
```

## 七、目录结构

```
.
├── data/
│   ├── raw/      # 原始数据（国家统计局）
│   └── clean/    # 清洗后数据（retail_cpi_clean.csv, category_retail_clean.csv）
├── scripts/
│   ├── 01_load_save.py    # 数据获取
│   ├── 02_clean.py        # 清洗治理
│   ├── 03_analysis.py     # 商业模型
│   ├── 04_visuals.py      # 静态图表
│   └── 05_dashboard.py    # 交互大屏
├── outputs/
│   ├── figures/           # 图表（fig01~fig14）
│   └── tables/            # 结果表（m1~m6）
├── docs/                  # 期末大论文、合规声明
├── requirements.txt
├── run_all.py             # 一键复现入口
└── README.md
```

## 八、图表索引

| 文件名 | 内容 | 对应模型 |
|---|---|---|
| fig01_retail_trend.png | 零售总额月度趋势 + 移动平均 | 模型1 |
| fig02_yoy_bar.png | 零售同比增速柱状图 | 模型1 |
| fig03_combo_cum.png | 当月/累计双轴组合图 | 模板复现 |
| fig04_retail_cpi_dual.png | 零售 vs CPI 双轴折线 | 模型4 |
| fig05_seasonal_decomp.png | 季节性分解 | 模型2 |
| fig06_seasonal_factor.png | 各月平均季节因子 | 模型2 |
| fig07_sarima_forecast.png | SARIMA 预测（含置信区间） | 模型3 |
| fig08_backtest.png | SARIMA 回测预测 vs 实际 | 模型3 |
| fig09_scatter_corr.png | 零售-CPI 散点回归 | 模型4 |
| fig10_pareto.png | 帕累托 / ABC | 模型5 |
| fig11_bcg.png | 波士顿矩阵 | 模型6 |
| fig12_pie_structure.png | 商品类别结构环形图 | 模型5 |
| fig13_heatmap_yoy.png | 同比增速热力图（年×月） | 模板复现 |
| fig14_box.png | 零售额按年箱线图 | 模板复现 |

## 九、AI 使用披露

本项目在论文撰写与代码组织过程中使用 AI 工具（豆包）辅助：数据清洗逻辑设计、模型选型建议、代码调试、报告文稿整理与润色。关键环节提示词示例见论文《结论与展望》章节的“AI 使用披露”。
