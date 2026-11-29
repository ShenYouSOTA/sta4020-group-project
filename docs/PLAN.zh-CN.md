# 工程计划

[English](PLAN.md) | 简体中文

**当前状态：** 最终规范流程（`final-tail-evaluation`）已在 50 只固定 A 股、116 期月度样本外收益（`2015-01-31` 至 `2024-08-31`）上全部运行完成，并通过产物契约校验与报告/演示文稿编译。

核心参考文档：
- Part 1–4 金融市场假设总览：[MARKET_ASSUMPTIONS.zh-CN.md](MARKET_ASSUMPTIONS.zh-CN.md)
- 预先登记实验设计：[FINAL_EXPERIMENT_DESIGN.md](FINAL_EXPERIMENT_DESIGN.md)
- 课程官方要求：[项目总指南](STA4020_Final_Project_Guideline_Fall2026.pdf) · [期末汇报指南](STA4020_Final_Presentation_Guideline_Fall2026.pdf) · [期末报告指南](STA4020_Final_Report_Guideline_Fall2026.pdf)

## 1. 截止时间与评分对齐

| 里程碑 | 日期 | 权重 | 要求与指南 |
| --- | --- | --- | --- |
| 中期讨论 | 11 月 23 日 – 11 月 27 日 | 20% | 各部分基准结果、端到端流程与期末模型方案（已完成）。 |
| 汇报幻灯片 | 12 月 13 日 23:59:59 | 40% | 10 分钟汇报（含问答）；涵盖方法论、相对 `1/N` 的样本外核心指标（年化收益、波动率、夏普比率、Calmar 比率、最大回撤）与批判性分析。见[期末汇报指南](STA4020_Final_Presentation_Guideline_Fall2026.pdf)。 |
| 最终报告 + 代码 + 数据 | 12 月 18 日 23:59:59 | 40% | 2,500–3,000 词书面报告（6 个必填章节：引言 10%、收益模型 20%、风险模型 20%、组合构建 20%、绩效评估 20%、结论 10%）、可复现代码及补充数据。见[期末报告指南](STA4020_Final_Report_Guideline_Fall2026.pdf)。 |

全部报告数值均由单一锁定的最终流水线（`sta4020-run-final`）产出，配置与哈希完整记录于 [`part4_evaluation/reports/final-tail-evaluation/manifest.json`](../part4_evaluation/reports/final-tail-evaluation/manifest.json)。

## 2. 项目进展

### 数据（齐备）

| 文件 | 内容 | 形状 / 范围 |
| --- | --- | --- |
| `data/monthly_returns.pkl` | 月度简单总收益率，宽表 | 355 × 5378，`1995-02` .. `2024-08` |
| `data/price.h5` | 日度复权价格及交易日历 | 324 MB，需 `h5py` |
| `data/mcap.pkl` | 月末市值，宽表 | 356 × 5634 |
| `data/daily_amount.pkl` | 日度成交额 | 186 MB |
| `data/BLACKLIST.pkl`, `data/UNTRADABLE.pkl` | 逐日排除标记 | 日度 |
| `data/FF5.csv` | Fama–French 五因子 | 357 行，截至 `2024-09` |
| `data/risk_free.csv` | 日度无风险利率 | 7,223 行 |
| `data/zz500.pk` | 中证 500 日行情 | 4346 × 7 |
| `data/addition/descriptors.zip` | 213 个月度描述变量，见[评估文档](ADDITION_DATA_ASSESSMENT.zh-CN.md) | 6,128 只，`1999-12` .. `2026-08`，解压 2.59 GiB |

所有数据均不含行业分类（见风险 R2 与 [MARKET_ASSUMPTIONS.zh-CN.md](MARKET_ASSUMPTIONS.zh-CN.md) §2.3）。

### Part 1 — 预期收益模型（已完成）

- 50 只固定资产池于 `2014-12-30` 锁定（`artifacts/part1/P1_Candidate_Universe.csv`）；116 个预测基准日（`2014-12-31` .. `2024-07-31`）对应 116 个月实际收益（`2015-01-31` .. `2024-08-31`）。
- 无界面构建（`sta4020-build-returns`）完整复现 11 因子 Fama–MacBeth 岭回归预测（`Rank IC +0.1270`，`ICIR 0.645`）、72 个月个股历史均值（`Rank IC -0.0650`）与预登记 6 个滞后财报描述变量扩展（`Rank IC +0.1294`）。
- 预登记准入门槛否决了财报扩展（`IC 增量 +0.0024`，95% CI `[-0.0005, +0.0054]`，MVO 夏普 `0.398 -> 0.391`，见 [`model_selection.json`](../part4_evaluation/reports/final-tail-evaluation/model_selection.json)），最终选用 11 因子 FM 预测（`artifacts/part1/final-tail-evaluation/fm.csv`）。
- 运行说明见 [Part 1 指南](../part1_return_model/README.md)；`uv run sta4020-check-artifacts` 核验 0 项契约错误。

### Part 2 — 协方差 / 风险模型（已完成）

- 四类估计器——宽截面因子模型 B（主模型）、窄池因子模型 A、扩展样本协方差与 Ledoit–Wolf——均已在相同 116 个基准日运行完毕（`sta4020-build-risk`）。
- 模型 B 自 `2005-02` 起每月选取前 800 只高流动性 A 股（初始含 119 期因子收益），以 $\sqrt{\text{mcap}}$ 加权约束 WLS 估计市场 + 8 大风格（单一市场行业截距），在 `116/116` 期严格正定（样本协方差仅 `89/116` 期正定）。
- 自 `2023-05` 月末起，活跃估计剔除退市股 `300330.SZ`，冻结其退市前特异方差并清零交叉协方差。
- 风险校准诊断（预测 vs 实际毛波动率、QLIKE、HAC Mincer–Zarnowitz、偏差检验、Ljung–Box $Q(6)$）记录于 [`risk_calibration.csv`](../part4_evaluation/reports/final-tail-evaluation/tables/risk_calibration.csv)。

### Part 3 — 投资组合构建（已完成）

- 五种组合（MVO、Black–Litterman、GMV、最大分散化、风险平价）在全部 116 个基准日运行完毕，统一执行纯多头满仓、单股 10% 目标上限与月末供应商可交易/黑名单掩码（`300330.SZ` 自 `2023-05` 起目标权重为 0）。
- 规范权重存放于 `artifacts/part3/final-tail-evaluation/`，并同步产出风险厌恶系数（$\lambda \in \{2, 5, 10\}$）、Black–Litterman 先验（均匀 vs 市值）、协方差模型（B、A、样本、Ledoit–Wolf）、收益预测（FM、扩展、历史均值）以及 L1 换手惩罚 MVO（$c = 0.001$）全套敏感性实验。

### Part 4 — 评估与交付物（已完成）

- 规范评估位于 [`part4_evaluation/reports/final-tail-evaluation/REPORT.md`](../part4_evaluation/reports/final-tail-evaluation/REPORT.md)，采用因果 `next_month_close` 延迟执行、Brent 求解的单边 10 bp 现金扣费及 `0 / 10 / 30 / 50 bp` 成本扫描。
- 全面报告课程要求的五项核心指标（**年化收益率、年化波动率、夏普比率、Calmar 比率、最大回撤**），并补充**历史 95% 预期亏空（ES）**、**最差单月亏损**、**配对循环块自助法 95% 夏普差置信区间**（`4,000` 次抽样，主块长 6 个月，敏感性 3 个月与 12 个月）、**Newey–West HAC Alpha**、精确**信号 vs 择时/执行归因**、分阶段表格及权重/执行诊断。
- 最终 PDF（`Final_Report.pdf`、`Final_Slides.pdf`）由 `docs/final_report.typ` 与 `docs/final_slides.typ` 直接读取规范 CSV 数据编译生成。

## 3. 产物接口

各部分通过包含显式 `Date` 列的长表或宽表 CSV 交接，单位统一为月度小数简单收益率。日期对齐 `Actual_Returns.csv` 的日历月末；月末 `t` 的预测映射至严格晚于 `t` 的首个实际月末。

| 文件 | 产出方 | 使用方 | 格式 |
| --- | --- | --- | --- |
| `artifacts/part1/final-tail-evaluation/fm.csv`（及 `artifacts/part1/P1_Expected_Returns.csv`） | Part 1 | Part 3 | 宽表：`Date` + 各资产列（下月预期简单收益率）。 |
| `artifacts/part1/Actual_Returns.csv` | Part 1 | Part 3, Part 4 | 宽表，列相同；`Date` 为收益实现月末。 |
| `artifacts/part1/P1_Candidate_Universe.csv` | Part 1 | 全部 | 50 只资产总名单。 |
| `artifacts/part2/final-tail-evaluation/P2_Covariance.csv` | Part 2 | Part 3 | 长表：`Date`, `Asset_1`, `Asset_2`, `Covariance`。每期完整 `N × N` 对称正定块，月度单位。 |
| `artifacts/part3/final-tail-evaluation/Portfolio_Weights.csv` | Part 3 | Part 4 | 长表：`Date`, `Model`, `Asset`, `Weight`。纯多头，按 `(Date, Model)` 权重和为 1，上限 10%。 |
| `artifacts/part3/OOS_Portfolio_Returns.csv` | Part 3 | Part 4 | `Date`, `Model`, `Portfolio_Return`（仅作核对；Part 4 通过 `next_month_close` 日度回测重算）。 |

契约规则：

1. 资产池取三个核心文件的交集，至少 20 只资产（规范运行为 50 只）。
2. 资产代码与 `P1_Candidate_Universe.csv` 完全一致。
3. 收益预测与协方差均采用单月小数单位。
4. 缺失月份直接报错，不填零。
5. 语义变更时新增文件或运行标签，不改动既有文件含义。

集成提交前运行 `uv run sta4020-check-artifacts` 核验。

## 4. 模块分工与已完成范围

- **Part 1 — 收益率模型：** 完成三级预测阶梯（历史均值、11 因子 FM 岭回归、6 个滞后财报扩展）、预登记准入门槛及 `2014-12-31` 前选池隔离核验。
- **Part 2 — 风险模型：** 完成 800 股宽截面 WLS 因子模型（模型 B）与模型 A、样本协方差、Ledoit–Wolf 对比；8 个 MAD 截尾风格（规则见[评估文档](ADDITION_DATA_ASSESSMENT.zh-CN.md) §4.1）；`300330.SZ` 退市方差冻结；样本外波动率、QLIKE、MZ 与 Ljung–Box $Q(6)$ 校准诊断。
- **Part 3 — 投资组合构建：** `part3_portfolio/Part3.py` 实现五种优化器、10% 上限、供应商掩码、风险厌恶与 BL 先验敏感性及 L1 换手惩罚 MVO（$c = 0.001$）。
- **Part 4 — 评估：** 因果延迟执行（`next_month_close`）、含 Calmar 比率的五项核心指标、厚尾历史 95% ES 与最差月损、配对循环块自助法夏普差置信区间（3m/6m/12m）、Newey–West HAC Alpha、精确 `gap = signal + timing` 归因、0–50 bp 成本扫描、分阶段拆解与权重/执行诊断。

**依赖顺序：** `data -> Part 1 预测 -> Part 2 协方差 -> Part 3 权重 -> Part 4 报告 -> Typst PDF`

## 5. 风险与缓解措施

| 编号 | 风险 | 影响 | 缓解措施 |
| --- | --- | --- | --- |
| R1 | 模型 A 早期历史偏短；模型 B 采用宽截面市值基准。 | 协方差偏差随市场状态与基准变化。 | 在相同日历与 `1/N` 路径上对比模型 B、A、样本与 Ledoit–Wolf。 |
| R2 | 所有供应商数据缺失行业分类。 | 行业块退化为单一市场截距。 | 在 [MARKET_ASSUMPTIONS.zh-CN.md](MARKET_ASSUMPTIONS.zh-CN.md) §2.3 与最终报告局限中显式披露；依赖八个风格因子。 |
| R3 | 单元测试模拟数据仅 24 个月。 | 不足课程 60 个月要求。 | 仅作单元测试冒烟校验；报告严格引用 `part4_evaluation/reports/final-tail-evaluation/`。 |
| R4 | 跨部分资产池不一致。 | 权重错配。 | 以 `P1_Candidate_Universe.csv` 为准，`checks.py` 强制严格交集校验。 |
| R5 | 选池、财报滞后或调仓时点前视偏差。 | 样本外结论失效。 | 倒数第二交易日 Part 1 信号、1 个月财报滞后、形成期 Part 2 选样与 `next_month_close` 延迟执行并经单元测试审计。 |
| R6 | 停牌/不可交易股票进入组合。 | 成交失真、收益虚高。 | Part 3 应用 `BLACKLIST`/`UNTRADABLE` 掩码；Part 4 冻结受限持仓并记录零息现金。 |
| R7 | 交易成本假设过于乐观。 | 高估高换手策略净收益。 | 报告 `0 / 10 / 30 / 50 bp` 扫描与 L1 换手惩罚 MVO（`c = 0.001`）。 |
| R8 | 厚尾与波动聚集下的高斯夏普检验失真。 | 低估夏普差异的抽样不确定性。 | 将历史 95% ES 与 4,000 次配对循环块自助法夏普差置信区间（3m/6m/12m）作为主推断方法替代高斯 Memmel 检验。 |
| R9 | 可复现性与交付物核验风险。 | 影响代码与报告评分。 | 锁定 `uv.lock`、SHA-256 `manifest.json`、单元测试集与单命令 `sta4020-run-final`。 |
| R10 | `300330.SZ` 退市（`2023-06` 起收益为 0）。 | 最小方差优化器将其误判为零风险资产。 | Part 3 与 `1/N` 自 `2023-05` 起设权重为 0；Part 2 冻结退市前特异方差；Part 4 作独立现金清算。 |
| R11 | 供应商发布时间戳与重述日志缺失。 | 存在潜在回填或报单截点延迟。 | 在 [FINAL_EXPERIMENT_DESIGN.md](FINAL_EXPERIMENT_DESIGN.md) 与 [MARKET_ASSUMPTIONS.zh-CN.md](MARKET_ASSUMPTIONS.zh-CN.md) 中明确披露边界。 |

## 6. 集成与复现工作流

- 分支 `part1/`、`part2/`、`part3/`、`part4/` 通过 PR 合入 `main`。
- 涉及 `artifacts/` 或流水线代码的 PR 需附 `uv run sta4020-check-artifacts` 与 `uv run pytest` 输出。
- 每次规范运行冻结至 `part4_evaluation/reports/<tag>/`，完整记录 `manifest.json` 与 `model_selection.json`。
- 在仓库根目录通过 `uv` 一键复现最终规范流程：

~~~bash
uv run sta4020-check-data
uv run --locked --extra risk --extra final sta4020-run-final --tag final-tail-evaluation-replay --mvo-turnover-penalty 0.001
~~~

## 7. 决策记录

| 日期 | 决策 | 原因 |
| --- | --- | --- |
| 2026-11-21 | 独立设立 `group-project` 仓库并直接纳入 `part2_risk_model/`。 | 隔离小组交付物，避免评分压缩包丢失子模块代码（见 `PROVENANCE.md`）。 |
| 2026-11-21 | 默认采用 11 因子 FM 预测与锁定的 50 股固定池。 | 替代旧验证版面板，避免幸存者清洗偏差。 |
| 2026-11-21 | 单边成本按 `0, 10, 30, 50 bp` 扫描；指标仅引用 Part 4 报告。 | `10 bp` 为基准，成本扫描揭示 MVO 在 `50 bp` 被 `1/N` 反超的临界点。 |
| 2026-11-22 | 采用宽截面模型 B（自 `2005-02` 起前 800 股）作为期末主风险模型。 | 将初始因子历史由 23 个月扩充至 119 个月，且全 116 期严格正定。 |
| 2026-11-22 | 预登记 6 个滞后 1 个月的财报描述变量及三条件晋级门槛。 | 防范前视与多重检验过拟合；经检验未达标，保留 11 因子 FM。 |
| 2026-11-29 | 采用 `next_month_close` 因果延迟执行与 L1 换手惩罚 MVO 敏感性（`c = 0.001`）。 | 消除同收盘执行前视，并验证有效降换手路径（`7.89x -> 6.16x`）。 |
| 2026-11-29 | 将历史 95% ES、最差月损、Calmar 比率与配对循环块自助法夏普差置信区间（3m/6m/12m）确立为 Part 4 规范评估（`final-tail-evaluation`）。 | 完整对齐期末报告与汇报指南，应对 A 股非正态厚尾与序列相关特征。 |

## 8. 完成标准

- 核心产物全部通过 `sta4020-check-artifacts`（50 只资产、116 个样本外月份 ≥ 60 个月要求）与 `pytest` 测试。
- 规范汇总表在同一口径下对比五种策略与可交易 `1/N` 的五项课程核心指标（**年化收益率、年化波动率、夏普比率、Calmar 比率、最大回撤**），并附厚尾**历史 95% ES** 与**最差单月亏损**。
- 采用序列相关稳健统计检验（**3m/6m/12m 配对循环块自助法 95% 夏普差置信区间**与 **Newey–West HAC Alpha**）区分统计显著性与经济幅度。
- 包含成本敏感性（`0–50 bp`）、换手惩罚（`c = 0.001`）、风险校准与分阶段结果表。
- Part 1–4 金融市场假设在 [MARKET_ASSUMPTIONS.zh-CN.md](MARKET_ASSUMPTIONS.zh-CN.md) 中显式阐述并与实证结果一一对应。
- 最终报告（2,500–3,000 词）与 10 分钟汇报幻灯片符合[期末报告指南](STA4020_Final_Report_Guideline_Fall2026.pdf)和[期末汇报指南](STA4020_Final_Presentation_Guideline_Fall2026.pdf)，干净仓库加 `data/` 可完全复现全部数值。
