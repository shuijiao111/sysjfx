# 《CDA 一级认证教材：商业数据分析》Python 实验整理

## 1. 整理范围与结论

源教材目录（只读使用，未修改）：

`C:\Users\牧濑红莉栖\Desktop\1《CDA 一级认证教材：商业数据分析》`

本文件夹把教材中 **Excel / Power BI / WPS 表格类案例**按“业务问题 → 数据模型 → 指标计算 → 可视化 → 业务结论”的逻辑迁移为 Python（pandas + matplotlib 等），可重复运行。源目录已检查：**没有 `.ipynb` 文件**，因此不存在需要从 ipynb 转成 `.py` 的代码；教材中的 `.xlsx`、`.pbix`、`.sql`、`.pdf`、`.docx`、`.pptx` 原文件均保留在源目录，不复制原数据，避免资料重复占用空间。

所有实验代码位于本目录的各章节文件夹，实验结果（CSV/PNG/实验报告.txt）统一位于 `outputs\` 下。

## 2. 运行环境与一键运行

- Python：本次整理环境为 `C:\Users\牧濑红莉栖\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe`
- 依赖见 `requirements.txt`：pandas、numpy、matplotlib、openpyxl、scipy、networkx。若需在新环境安装：`pip install -r requirements.txt`
- 在 `C:\Users\牧濑红莉栖\Desktop\商业数据分析` 目录执行：

```powershell
$env:PYTHONIOENCODING="utf-8"
python run_all.py
```

`run_all.py` 会自动发现章节子目录下的所有 `.py`（排除自身与 `__pycache__`），逐个运行并生成 `run_all_report.txt`，记录成功/失败与耗时。单个实验也可以在项目根目录用 `python 对应脚本.py` 运行。

## 3. 公共模块 `cda_common.py`

- `src(*parts)`：按源教材相对路径定位数据文件；
- `out_dir(name)`：创建并返回 `outputs\<name>`，自动生成带中文的图表/报告；
- `read_csv_auto()`：依次尝试 utf-8、gbk、gb18030、latin1 读取源数据；
- `Report`：把控制台关键结果写成每个实验目录下的 `实验报告.txt`；
- `save_fig()` / `save_table()`：统一保存 matplotlib 图和 CSV。

因此脚本不依赖当前工作目录；默认路径就是本机源教材目录。若把源教材移到别处，改 `cda_common.py` 顶部的 `DEFAULT_SOURCE` 即可。

## 4. 章节与脚本映射

| 章节 | 脚本 | 源材料 | 迁移内容与产出目录 |
|---|---|---|---|
| 第1章 数据分析思维 | `01_数据分析思维\01_商场销售数据_维度模型.py` | 商场销售 Excel | 事实表/维度表、订单与日期粒度、销售额/毛利；`outputs\ch01_dimension_model` |
| 第1章 数据分析思维 | `01_数据分析思维\02_银行关系模型_PowerBI演示.py` | 银行关系模型 CSV / Power BI 演示 | 6 表关系、多对多桥表 disp、性别/年头贷款/卡片类型分析；`outputs\ch01_bank_relationship` |
| 第2章 数据分析方法 | `02_数据分析方法\01_基础分析范式_BCG_RFM_忠诚度_同期群_漏斗_相关.py` | 波士顿矩阵、RFM、忠诚度、同期群、漏斗、相关分析 Excel | 六个范式全部用 pandas 重算并复现参考思路；`outputs\ch02_base_paradigms` |
| 第2章 数据分析方法 | `02_数据分析方法\02_扩展分析方法_趋势_对比_构成_分布_关系_桑基.py` | 趋势/对比/构成/分布/关系/桑吉图 Excel | 趋势、同比对比、构成、分布、相关关系、跨类别桑基流；`outputs\ch02_extended_methods` |
| 第2章 数据分析方法 | `02_数据分析方法\03_Excel函数迁移_公式逻辑到Python.py` | WPS/Excel 函数案例 | IF/AND/OR、阶梯水电费、COUNTIF/SUMIF、日期、VLOOKUP、INDEX/MATCH、INDIRECT 省市区联动；`outputs\ch02_excel_functions` |
| 第2章 数据分析方法 | `02_数据分析方法\04_PowerBI_ETL清洗合并与人力学生案例.py` | Power BI ETL/合并/人力学生案例 | ETL 清洗、拆列/合并、附件查询、人力资源/学生成绩案例；`outputs\ch02_powerbi_etl_hr_student` |
| 第2章 数据分析方法 | `02_数据分析方法\05_PowerBI案例1_分省销售分析.py` | Power BI 案例1 五个 CSV | 星型模型（明细→订单→产品/品类/雇员），KPI/帕累托/员工/类别/同比；`outputs\ch02_powerbi_case1_region_sales` |
| 第2章 数据分析方法 | `02_数据分析方法\06_PowerBI案例2_服装零售分析.py` | 服装零售 12 个 sheet | 订单头+明细+商品维表、成本/毛利/折扣/客单/连带率、店铺/员工目标达成；`outputs\ch02_powerbi_case2_retail` |
| 第2章 数据分析方法 | `02_数据分析方法\07_统计制图原理_销售数据可视化.py` | 统计制图原理 sale.csv | 折线/柱状/100%堆叠/散点/饼图与图表选择原则；`outputs\ch02_chart_principles` |
| 第8章 SQL语言基础与Mysql入门 | `08_SQL语言基础与Mysql入门\01_SQL查询与pandas_SQLite迁移.py` | 第8章 mysql_csv 数据 + SQL基础语法 | SQLite 中执行 WHERE/表达式/CASE/GROUP BY/HAVING/LEFT JOIN/窗口函数/子查询，并与 pandas groupby 对照；`outputs\ch08_sql_sqlite_demo` |
| 第3章 商业数据分析框架 | `03_商业数据分析框架\01_收入趋势分析.py` | 收入趋势分析 Excel | 年度/月度同比、环比、省份帕累托；`outputs\ch03_case1_revenue_trend` |
| 第3章 商业数据分析框架 | `03_商业数据分析框架\02_财务费用分析.py` | 财务总费用/三大期间费用/管理费用明细 | 费用总额构成、期间费用与明细项变动、增降幅；`outputs\ch03_case2_finance_expense` |
| 第3章 商业数据分析框架 | `03_商业数据分析框架\03_电商平台精准营销.py` | 电商平台精准营销 Excel | 性别/年龄/品类/支付偏好、女性+50岁客群交叉与营销建议；`outputs\ch03_case3_ecommerce_marketing` |
| 第5章 业务数据分析 | `05_业务数据分析\01_银行理财产品销售看板.py` | 银行理财产品销售看板 Excel | 目标完成率、时间进度、缺口、日均；风险/品类/年龄/收入/学历/购买目的交叉；`outputs\ch05_bank_wealth_dashboard` |
| 第5章 业务数据分析 | `05_业务数据分析\02_贷款申请归因分析.py` | 贷款申请归因 Excel | 总申请量变化拆解，渠道贡献度/变化率/贡献度合计100%；`outputs\ch05_bank_loan_attribution` |
| 第7章 指标体系构建方法 | `07_指标体系构建\01_指标体系设计模板与指标数据标准.py` | 指标体系设计模板 Step1/Step2 | Step1 空模板识别、Step2 KPI 清单与口径字段、转化类指标抽取；`outputs\ch07_ch13_indicator_system` |
| 第9章 用户标签体系与用户画像专题 | `09_用户标签与画像\01_银行信用卡客户画像.py` | 银行客户 accounts/card/clients/disp/district/loans/trans/order | 客户级交易/贷款/卡片聚合、年龄/活跃/金额/贷款/高价值标签与画像仪表板；`outputs\ch09_bank_customer_profile` |
| 第10章 使用效应分解方法做预报 | `10_效应分解与预测\01_AirPassengers与信用卡消费额_效应分解预测.py` | AirPassengers.csv、信用卡消费额-含节日/去除节日 Excel | 趋势+12月季节指数分解、留出最后12月回测、12个月预测、节假日效应；`outputs\ch10_effect_decomposition_forecast` |
| 第13章 指标体系管理 | `13_指标体系管理\01_指标数据标准与维度管理.py` | 基础数据标准模板、指标数据标准模板 | 指标标准定义、维度定义、维度值代码、维度树、客户主题基础标准读取与质量校验；`outputs\ch13_indicator_management` |

## 5. 关键口径与教学要点

1. **第2章基础范式**
   - BCG：市场占有率、市场增长率、平均分界阈值划分明星/问题/现金牛/瘦狗；
   - RFM：分析基准日 2019-08-03；消费频次按“流水号”去重计数（不是按行数）；用户 641397 有 15 行交易记录但仅有 2 个不同流水号，必须按唯一流水号算频次；
   - 用户忠诚度：基准日 2021-01-01，以 13 周（截止 2020-10-02）窗口区分最近活跃/流失/潜在客户，再按消费次数和消费额的四分位分段评分；
   - 同期群：按注册日期分组，计算注册后第 0~29 日的留存矩阵；
   - 相关：皮尔逊相关系数与一元线性回归要同时报告 r、R²、p 值；
   - 漏斗：区分“步骤转化率”和“总转化率”。
2. **Power BI 迁移逻辑**
   - Power BI 的“关系模型”对应 pandas 的 `merge`（内/左/一对多/多对多桥表）；DAX 度量对应分组聚合或自定义函数；
   - 筛选上下文用布尔索引/条件分组模拟；切片器/交互筛选在 Python 中通过参数化子集分析或 plotly/HTML 扩展；本整理重点是可复现的数据处理与静态图表；
   - Power Query 的拆分、合并、透视、去重、类型转换对应 pandas 的 `str.split/explode/str.get/concat/pivot_table/drop_duplicates/astype`。
3. **图表迁移**：Power BI 柱状、折线、饼图、矩阵、漏斗、散点、桑基等用 matplotlib/networkx 复现，图表均写入 outputs，报告文字解释业务含义而不是只展示代码。
4. **指标标准**：第13章模板有两行表头；基础数据标准示例只有一条有效客户标准记录，末尾残留 `/` 行需剔除；“维度定义”与“维度值代码”展示的是不同示例维度（PA-* vs AC0001），不能简单按编码强绑定。
5. **信用卡节日效应**：源数据中“含节日”表金额量级为元，而“去除节日”表通常为万元左右，脚本统一按 `/10000` 换算为万元后比较；该换算为口径假设，业务解读时应先确认单位。

## 6. 未做代码迁移的教材内容（说明）

- 第8章 SQL/MySQL：教材主要是 SQL 语法、开窗函数 PDF 和 MySQL 导库教程；`08_SQL语言基础与Mysql入门` 已补充 SQLite + pandas 的查询对照实验，但未连接本机 MySQL 服务，MySQL 专用函数（如 WEEKDAY）在脚本中用 SQLite `strftime('%w', date)` 做了等价转换。
- 第11章 数据治理、第12章 数据模型与数据建模：源目录只有标准/白皮书 PDF（GBT 数据管理能力成熟度、阿里云数据模型白皮书等），属于理论与规范资料，无配套 Excel/PB 案例。
- 第9章标签体系参考中的 PDF/PPT 报告与图片资料是业务参考，不作为可执行数据源；信用卡客户 CSV 已迁移为画像实验。
- 其他 Power BI `.pbix` 外部视觉对象文件（如 BoxWhisker、Histogram、radar、Sankey）已在方法层面用 matplotlib/networkx 实现相应图表逻辑。

## 7. 重新运行与扩展

- 新增实验：在对应章节目录放 `*.py`，确保 `from cda_common import ...` 可导入，输出写到 `out_dir("自定义输出名")`，运行 `run_all.py` 会自动纳入；
- 查看每个实验的文字解释：`outputs\<chXX_output>\实验报告.txt`；
- 检查运行结果汇总：`run_all_report.txt`。
