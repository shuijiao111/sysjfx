# 数据字典（Schema 说明）

本目录 `data/` 采用「原始数据层（raw）→ 清洗治理层（clean）」的分层结构。所有 CSV 统一使用
`utf-8-sig` 编码（兼容 Excel 打开），日期统一为 `YYYY-MM-DD` 格式，数值为浮点型（亿元 / 百分比）。

## 1. 原始数据层 `data/raw/`

由 `scripts/01_load_save.py` 通过 AKShare 白名单接口获取并落盘，保留国家统计局原始字段。

| 文件 | 内容 | 关键字段 |
|---|---|---|
| `retail_monthly.csv` | 社会消费品零售总额（月度） | 月份、当月零售额、同比增长、环比增长、累计零售额、累计同比增长 |
| `cpi_monthly.csv` | 居民消费价格指数 CPI（月度） | 月份、全国/城市/农村 的当月、同比增长、环比增长、累计指数 |

> 原始字段名以 AKShare 实际返回为准（例如「2026年09月份」等文本月份），由 `02_clean.py` 统一
> 解析为规范化的 datetime 月份。

## 2. 清洗治理层 `data/clean/`

由 `scripts/02_clean.py` 生成，字段名已规范化，供 `03_analysis.py`、`04_visuals.py`、
`05_dashboard.py` 直接复用。

### 2.1 `retail_cpi_clean.csv` —— 零售—CPI 月度对齐主表（事实表）

| 字段 | 类型 | 含义 |
|---|---|---|
| `month` | datetime | 月份（月频，YYYY-MM-01） |
| `retail` | float | 当月社会消费品零售总额（亿元） |
| `retail_yoy` | float | 当月同比增长（%） |
| `retail_mom` | float | 当月环比增长（%） |
| `retail_cum` | float | 累计零售总额（亿元） |
| `retail_cum_yoy` | float | 累计同比增长（%） |
| `ma12` | float | 12 个月移动平均（亿元） |
| `cpi_yoy` | float | 全国 CPI 同比增长（%），按月份左连接 |
| `month_missing` | int | 缺失值插值标记（1=经插值补齐，0=原始公布） |
| `flag_outlier` | int | IQR 异常值标记（1=超界，0=正常） |
| `year` | int | 年份 |
| `month_no` | int | 月份序号（1–12） |

### 2.2 `category_retail_clean.csv` —— 分商品类别补充表（维度扩展表，synthetic）

| 字段 | 类型 | 含义 |
|---|---|---|
| `category` | str | 商品类别（如 汽车、粮油食品、家电等 16 类） |
| `month` | datetime | 月份 |
| `retail` | float | 该类别当月零售额（亿元） |
| `retail_yoy` | float | 该类别当月同比增速（%） |
| `source` | str | 数据来源标记，恒为 `synthetic`（Faker 生成，非官方数值） |

> 说明：分商品类别明细由 Faker 以固定随机种子（2026）按给定 Schema 生成，仅用于帕累托/ABC 与
> 波士顿矩阵等结构分析的**演示**，绝对数值不反映国家统计局官方口径，已在文件与论文中单独标注。

## 3. 关系说明

主表 `retail_cpi_clean.csv` 为**事实表**，补充表 `category_retail_clean.csv` 为**维度扩展表**，
二者通过「月份」字段对齐，构成清晰的主外键结构，便于多表关联与下钻分析。
