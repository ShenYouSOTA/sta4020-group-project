# Part 1–4 金融市场假设总览

[English](MARKET_ASSUMPTIONS.md) | 简体中文

本项目的每一项建模决策都隐含了对中国 A 股收益生成机制、协方差结构、微观交易摩擦与尾部风险的具体金融假设。将各部分的市场假设显式化，能够清晰回答：**为什么**这样设计模型、设计选择**如何**从信号层逐级传导至最终净值，以及各模型的**适用边界**在哪里。

下文所有实证数值均来自规范期末评估 [`part4_evaluation/reports/final-reviewed/REPORT.md`](../part4_evaluation/reports/final-reviewed/REPORT.md) 及其 [`tables/`](../part4_evaluation/reports/final-reviewed/tables/performance_summary.csv) 汇总表（50 只固定 A 股、`2015-01-31` 至 `2024-08-31` 共 116 个月样本外区间）。实验协议见 [FINAL_EXPERIMENT_DESIGN.md](FINAL_EXPERIMENT_DESIGN.md)。

---

## 核心总览矩阵

| 模块 | 金融市场假设 | 核心建模决策 | 代码与验证锚点 | 实证证据与已知边界 |
| --- | --- | --- | --- | --- |
| **Part 1**<br>预期收益模型 | 截面风险溢价随时间变化，弱式量价/波动异象优于静态个股历史均值；A 股收益厚尾且易受多重检验过拟合影响；财报数据存在披露滞后。 | 72 个月滚动 Fama–MacBeth 截面岭回归（$\lambda = 0.10$，11 个候选特征）；截面中位秩缩放 $\sqrt{12}(u - 0.5)$ 与 1%/99% 目标缩尾；6 个月循环块重采样 + Benjamini–Yekutieli FDR 筛选（$q \le 0.10$）；倒数第二个交易日收盘（`t-1` 日）生成信号；按时间切分的滞后 1 个自然月的财报准入门槛；于 `2014-12-30` 锁定 50 只固定资产池。 | [`forecasts.py`](../src/sta4020_project/part1/forecasts.py)、[`features.py`](../src/sta4020_project/part1/features.py)、[`model_selection.json`](../part4_evaluation/reports/final-reviewed/model_selection.json) | FM 的平均 Rank IC 为 0.127。财报扩展未通过前 56 个月的准入规则，后 60 个月按此前选择评估。缺少时点公告与重述日志。 |
| **Part 2**<br>协方差 / 风险模型 | 个股联动受低维系统性因子驱动；风格溢价具全市场属性且特异方差随市值呈异方差性；描述变量含极端异常值；退市不等于零风险。 | Barra 风格分解 $\Sigma_t = X_t F_t X_t^\top + \mathrm{diag}(s_t^2)$；宽截面模型 B 自 `2005-02` 起每月选取前 800 只高流动性 A 股（初始含 119 期因子收益），以 $\sqrt{\text{mcap}}$ 加权约束 WLS 估计市场 + 8 大风格；月度 $5 \times 1.4826 \times \text{MAD}$ 截尾与市值加权中心化；`2023-05` 起冻结 `300330.SZ` 退市前特异方差并清零交叉协方差。 | [`broad_risk.py`](../src/sta4020_project/part2/broad_risk.py)、[`styles.py`](../src/sta4020_project/part2/styles.py)、[`risk.py`](../src/sta4020_project/part2/risk.py)、[`factor_model.py`](../part2_risk_model/src/risk_model/factor_model.py)、[`test_risk.py`](../tests/test_risk.py) | 模型 B 全部 116 期正定。固定目标 1/N 的预测波动率为 42.3%，实现为 35.6%。 |
| **Part 3**<br>投资组合构建 | 五类优化器分别对应不同的收益可预测性与分散化信念；A 股机构组合受纯多头、个股集中度上限及换手摩擦约束。 | 在统一纯多头（$w_i \ge 0$）、满仓（$\sum w_i = 1$）、单股 10% 上限（$w_i \le 0.10$）及月末可交易掩码下对比：MVO（$\lambda = 5$）、Black–Litterman（$\Omega = 2\tau\,\mathrm{diag}(\Sigma)$，均匀先验为主、市值先验敏感性）、GMV、最大分散化、风险平价；补充 L1 换手惩罚 MVO（$c = 0.001$）。 | [`Part3.py`](../part3_portfolio/Part3.py)、[`test_descriptors_and_part3.py`](../tests/test_descriptors_and_part3.py)、[`portfolio_sensitivity.csv`](../part4_evaluation/reports/final-reviewed/tables/portfolio_sensitivity.csv) | MVO 净夏普 0.406，前 25 等权为 0.460。L1 惩罚把年化成交额从 7.90x 降至 6.16x。 |
| **Part 4**<br>交易执行、厚尾风险与统计推断 | 月末信号无法在同一收盘瞬间成交；停牌、涨跌停与现金扣费会扭曲实际持仓；A 股收益的厚尾、偏度与序列相关会令正态夏普检验低估不确定性。 | 因果延迟执行（`next_month_close`）：月末 `t` 冻结目标，于次月 `t+1` 首个交易日收盘成交，将自然月收益拆分为成交前漂移段与成交后持仓段；停牌/缺价冻结旧仓、黑名单禁买、未成交留存零息现金、Brent 法非线性求解单边 10 bp 现金扣费（0/10/30/50 bp 扫描）；历史 95% 预期亏空（ES）、最差月损、4,000 次配对循环块自助法夏普差 95% CI（3m/6m/12m）、Newey–West HAC Alpha 与成交前后账本归因。 | [`backtest.py`](../src/sta4020_project/part4/backtest.py)、[`metrics.py`](../src/sta4020_project/part4/metrics.py)、[`stats.py`](../src/sta4020_project/part4/stats.py)、[`attribution.py`](../src/sta4020_project/part4/attribution.py)、[`test_delayed_execution.py`](../tests/test_delayed_execution.py)、[`test_metrics.py`](../tests/test_metrics.py) | MVO 相对 1/N 的夏普差区间为 `[-0.123, +0.268]`。供应商发布时间与成交容量仍待核实。 |

---

## Part 1 — 预期收益模型的金融市场假设

### 1.1 时变截面风险溢价 vs. 静态个股均值

- **市场假设：** A 股个股预期收益并非平稳常数，无法仅靠单只股票自身的历史平均收益可靠外推；相反，预期收益随可观测的截面特征（市值、成交额流动性、短中期动量与反转、波动率及统计 PCA 载荷）在横截面与时间维度上动态变化。
- **建模决策：** 相对于每只股票各自计算过去 72 个月均值的基准（`historical`），Part 1 在宽口径沪深可交易截面上采用 **72 个月滚动 Fama–MacBeth 截面岭回归**（斜率正则化 $\lambda = 0.10$，截距不惩罚），对 11 个量价/波动/PCA 候选因子逐月拟合再对斜率取时间均值（见 [`forecasts.py`](../src/sta4020_project/part1/forecasts.py) 中的 `fama_macbeth_ridge`）。
- **实证证据：** 见 [`return_forecasts.csv`](../part4_evaluation/reports/final-reviewed/tables/return_forecasts.csv) 与 [`forecast_portfolios.csv`](../part4_evaluation/reports/final-reviewed/tables/forecast_portfolios.csv)：
  - **Fama–MacBeth（11 候选因子）** 的平均 Rank IC 为 0.127，下游 MVO 净夏普为 0.406，净年化为 10.99%。
  - **72 个月个股历史均值** 的平均 Rank IC 为 −0.065，下游 MVO 净夏普为 0.072，净年化为 -1.53%。
  - 个股历史均值的负 Rank IC 体现了 A 股显著的长期均值回归特征：过去数年的高收益股往往在未来跑输，因此“静态个股均值”假设会系统性地反向配置。

### 1.2 非正态厚尾、极端值与多重检验风险

- **市场假设：** A 股截面特征与月度个股收益具有显著偏度与厚尾，且月度因子 IC 存在时间自相关；若缺乏稳健缩放与多重检验控制，在多因子筛选中极易产生伪显著信号。
- **建模决策：**
  1. **截面中位秩标准化**（[`forecasts.py`](../src/sta4020_project/part1/forecasts.py) 中的 `rank_features`）：将原始特征映射为均匀中位秩 $u \in (0, 1)$ 并按 $\sqrt{12}(u - 0.5)$ 缩放至均值 $0$、方差 $1$，消除极端值与单调非线性尺度失真，缺失值居中填 $0$。
  2. **目标收益缩尾：** 每月训练目标收益在 `1%` 与 `99%` 分位截尾（`training_statistics`），防止极端涨跌停个股主导截面斜率。
  3. **考虑序列相关的 FDR 筛选**（`screen_factors`、`block_draws`、`by_adjust`）：要求每月至少 `100` 对有效样本、72 个月内至少 `48` 个有效月份，采用 **6 个月循环块重采样**（`1,999` 次抽样，种子 `4020`）检验 Spearman Rank IC，并用允许因子间任意相关性的 **Benjamini–Yekutieli FDR**（$q \le 0.10$）动态准入。

### 1.3 信息到达时点与财报披露滞后

- **市场假设：** 量价与成交额信息在当日收盘即可观测，而财务报表存在披露延迟，直接当期使用会引入前视偏差。
- **建模决策：**
  1. **倒数第二个交易日收盘（`t-1` 日）生成信号：** Part 1 在每月倒数第二个交易日收盘计算信号（[`features.py`](../src/sta4020_project/part1/features.py) 中的 `signal_close`），拟合仅使用截至 `t-1` 月已实现的成熟标签（例如 12 月信号最晚仅用到 10 月特征配对 11 月实际收益）。
  2. **按时间切分的滞后 1 个自然月的财报扩展与准入门槛：** 选取 6 个财务描述变量（账面市值比、盈利收益率、投入资本回报率、毛利率/总资产、应计项、杠杆率），统一滞后 **1 个自然月**进入模型，并受预先设定的三项晋级条件约束（见 [FINAL_EXPERIMENT_DESIGN.md](FINAL_EXPERIMENT_DESIGN.md)）：(i) 月度 Rank IC 增量的 6 个月配对块自助法 95% 置信区间严格为正；(ii) 在高于或等于中位覆盖率的月份中 IC 增量为正；(iii) 单边 10 bp 下的 MVO 净夏普不低于 11 因子 FM 基准。
- 前 56 个月的 IC 增量为 0.0036，95% 区间为 [−0.0004, +0.0078]。规则保留 FM，后 60 个月的净 MVO 夏普为 0.330。全样本对照仅作描述。供应商缺少历史公告时间和财报重述记录，固定滞后仍依赖数据可用性假设。[模型选择](../part4_evaluation/reports/final-reviewed/model_selection.json)

### 1.4 固定资产池实验控制

- **市场假设：** 若投资标的随时间动态更换，不同模块间的绩效差异会与成分调整和幸存者偏差混杂。
- **建模决策：** 50 只股票资产池（`artifacts/part1/P1_Candidate_Universe.csv`）于 `2014-12-30` 一次性锁定（仅使用截至 2014 年 11 月的成熟标签），并贯穿全部 116 个样本外月份——完整保留随后于 2023 年中退市的 `300330.SZ`。
- **边界：** 保留退市股避免了幸存者清洗偏差，但也意味着固定 50 股池反映的是 2014 年末选定的市值与流动性群体，而非持续更新的动态指数。

---

## Part 2 — 协方差 / 风险模型的金融市场假设

### 2.1 低维系统性因子结构

- **市场假设：** 股票收益联动由少数系统性市场/风格因子与相互正交的个股特异噪声共同驱动。在月度历史样本量接近或小于股票数（$T \approx N = 50$）时，无约束样本协方差矩阵会出现秩亏与病态特征值，放大组合优化误差。
- **建模决策：** Part 2 将月度超额收益协方差分解为
  $$\Sigma_t = X_t F_t X_t^\top + \mathrm{diag}(s_t^2)$$
  其中 $X_t$ 为月初因子暴露，$F_t$ 为已实现因子收益的扩展窗口样本协方差，$s_t^2$ 为 50 股池特异残差方差的扩展窗口估计（[`broad_risk.py`](../src/sta4020_project/part2/broad_risk.py) 中的 `forecast_components`）。
- **实证证据：** 见 [`covariance_diagnostics.csv`](../part4_evaluation/reports/final-reviewed/tables/covariance_diagnostics.csv)：无约束 `Sample` 协方差仅在 `89/116` 期正定（`27` 期早期样本秩亏，最小特征值 `-1.68e-16`），而 `模型 B`（`116/116`，最小特征值 `0.00316`）、`模型 A`（`116/116`，`0.00278`）和 `Ledoit–Wolf`（`116/116`，`0.00331`）在全样本严格正定。

### 2.2 全市场因子定价与市值异方差加权

- **市场假设：** 系统性风格因子收益（市场 + 8 大风格：规模、价值、动量、短期反转、残差波动、流动性、质量、杠杆）在全 A 股市场统一定价，而非仅存在于 50 只股票内部；同时个股特异方差随公司规模增大而减小（$\mathrm{Var}(\epsilon_i) \propto 1 / \sqrt{\text{mcap}_i}$）。
- **建模决策：**
  - **宽截面因子估计（模型 B）：** 相比在 50 只股票窄池上自 `2013-01` 起估计的模型 A（`2014-12-31` 首期仅含 `23` 个月因子历史），模型 B 自 `2005-02` 起每月选取具备完整形成期风格的**前 800 只最大市值正市值 A 股**估计因子收益（首期即具备 `119` 个月因子历史，全部 `235` 个宽截面月均满额达到 `800` 只；见 [`broad_risk.py`](../src/sta4020_project/part2/broad_risk.py) 中的 `estimate_history`），并在观测次月收益前将 50 股池映射至同一宽截面标准化坐标系。
  - **$\sqrt{\text{mcap}}$ 加权约束 WLS：** 截面因子回归以 $\sqrt{\text{mcap}_i}$ 作为权重（[`part2_risk_model`](../part2_risk_model/src/risk_model/factor_model.py) 中的 `factor_model.py`），在 $\mathrm{Var}(\epsilon_i) \propto 1 / \sqrt{\text{mcap}_i}$ 假设下等价于广义最小二乘（逆方差加权），防止小盘高噪声个股扭曲风格收益估计。
- **实证证据：** 全部 `235` 期宽截面拟合多重共线性良好（月度最大 VIF 为 `3.36`，风格间中位绝对相关系数最大为 `0.36`，前五特征值占迹比例最高为 `69.7%`）。在下游 MVO 上，模型 B 相比窄池模型 A 显著降低了组合年化换手率（`7.90x` vs `10.23x`，见 [`risk_portfolios.csv`](../part4_evaluation/reports/final-reviewed/tables/risk_portfolios.csv)）。

### 2.3 稳健描述变量缩放与缺失行业分类边界

- **市场假设：** 原始基本面与量价描述变量存在极端异常值；理想的多因子风险模型应将行业冲击与风格冲击正交分离。
- **建模决策：** 在 [`styles.py`](../src/sta4020_project/part2/styles.py)（`transform_component`）中，各形成期描述变量按需取对数（规模、换手率）、对齐方向（短期动量与应计项反向计入反转与质量）、以截面中位数为中心进行 **$5 \times 1.4826 \times \text{MAD}$** 异常值截尾，并在宽样本内做**市值加权中心化**与样本标准差缩放。
- **已知边界：** 由于全部供应商数据均不含申万/中信/GICS 行业标签，行业块退化为与市场因子并列的**单一市场截距**（系数约束为零）。行业层面的共同波动因此被风格暴露或特异方差吸收，无法单独开展行业风险归因。

### 2.4 退市股风险连续性

- **市场假设：** 退市股（`300330.SZ`）自 2023 年 6 月起收益序列归零，若直接纳入常规协方差估计会被误判为零波动无风险资产，诱导最小方差类优化器重仓配置。
- **建模决策：** 自 `2023-05` 基准日起，Part 2 将 `300330.SZ` 移出活跃估计截面，**将其自身方差冻结于退市前最后特异方差估计**并将所有交叉协方差置零（[`risk.py`](../src/sta4020_project/part2/risk.py) 中的 `restore_delisted_asset`），同时 Part 3 与 1/N 基准强制其目标权重为零。

### 2.5 无条件扩展窗口协方差 vs. 波动率聚集

- **市场假设与实证边界：** 因子收益与残差的扩展窗口样本协方差隐含二阶矩长期平稳假设，用更低的估计方差换取较慢的波动状态响应。
- **实证证据：** 见 [`risk_decomposition.csv`](../part4_evaluation/reports/final-reviewed/tables/risk_decomposition.csv) 与 [`risk_calibration.csv`](../part4_evaluation/reports/final-reviewed/tables/risk_calibration.csv)：
  - 模型 B 对截面风险结构刻画稳健（MVO 因子方差占比 `93.8%`，1/N 为 `97.7%`）。
  - 固定目标 1/N 的 B 模型预测年化波动率为 42.3%，实现为 35.6%，QLIKE 为 −3.509。执行组合的风险另行评价。
  - 四种模型的 Ljung–Box 检验均为 $p < 0.001$，表明波动聚集仍存在。

---

## Part 3 — 投资组合构建的金融市场假设

### 3.1 五种收益可预测性与分散化信念体系

[`Part3.py`](../part3_portfolio/Part3.py) 中的五种优化策略在完全相同的可交易资产池与模型 B 协方差矩阵（对称化并对小于 $10^{-10}$ 的特征值设下界）上求解月度纯多头组合，对应五种迥异的金融市场信念：

| 策略 | 隐含金融市场信念 | 数学形式 | 规范实证结果（`10 bp`，模型 B） |
| --- | --- | --- | --- |
| **均值—方差优化（MVO）** | 预期收益预测具有足够信噪比，可直接与组合方差（及换手成本）做效用权衡。 | $\max_w\; w^\top \mu - \frac{\lambda}{2} w^\top \Sigma w$，$\lambda = 5$（月度单位；敏感性 $\lambda \in \{2, 5, 10\}$） | 净年化 10.99%，夏普 0.406，最大回撤 -52.1%，年化换手 7.90x。 |
| **Black–Litterman（BL）** | 原始收益预测存在估计噪声，应将主观观点收缩向市场均衡先验 $\Pi = \lambda \Sigma w_M$。 | 融合 $\Pi$ 与 FM 超额收益观点（$\Omega = 2\tau\,\mathrm{diag}(\Sigma)$；主实验均匀先验，敏感性市值先验） | 净年化 7.67%，夏普 0.325，最大回撤 -47.6%，年化换手 4.14x。 |
| **全局最小方差（GMV）** | 预期收益预测噪声过大不宜采信，仅最小化组合总方差即可提升风险调整收益。 | $\min_w\; w^\top \Sigma w$ | 净年化 3.76%，夏普 0.218，最大回撤 -49.9%，年化换手 3.43x。 |
| **最大分散化（MaxDiv）** | 资产预期超额收益与自身独立波动率成正比（$\mu_i \propto \sigma_i$），故最大化 $\frac{w^\top \sigma}{\sqrt{w^\top \Sigma w}}$ 最优。 | $\max_w\; \frac{\sum_i w_i \sigma_i}{\sqrt{w^\top \Sigma w}}$ | 净年化 -2.81%，夏普 0.049，最大回撤 -73.5%，年化换手 2.45x。 |
| **风险平价（RP）** | 收益不可预测，应令每只成分股的边际方差贡献相等。 | 令可交易资产的 $w_i (\Sigma w)_i$ 相等 | 净年化 7.53%，夏普 0.322，最大回撤 -50.7%，年化换手 0.97x。 |

固定目标 `1/N` 是主基准。FM 前 25 等权与前 20 敏感性采用同股票池、同费率和同执行路径，净夏普分别为 0.460 和 0.543。BL 的共同尺度 $\tau$ 在后验均值中约去，优化仍使用原始协方差。

### 3.2 A 股机构交易约束与 L1 换手惩罚

- **市场假设：** 真实 A 股公募/机构纯多头组合面临融券卖空限制、单票持仓集中度上限、停牌/黑名单过滤以及不可忽视的双边交易成本。
- **建模决策：**
  1. **统一可行域：** 纯多头（$w_i \ge 0$）、满仓（$\sum_i w_i = 1$）、目标权重 **10% 单票上限**（$w_i \le 0.10$），并对 `BLACKLIST.pkl`、`UNTRADABLE.pkl` 及退市后的 `300330.SZ` 强制目标权重为零。
  2. **L1 换手惩罚 MVO（`c = 0.001`）：** 在 MVO 目标中加入 $c \sum_i |w_i - w_{i,\text{ref}}|$，其中 $w_{i,\text{ref}}$ 为组合经决策月末收盘市值漂移后的实际股票权重（净值包含未投资现金），直接将组合优化与交易执行成本打通（见 [`mvo-turnover/performance_summary.csv`](../part4_evaluation/reports/final-reviewed/experiments/mvo-turnover/performance_summary.csv)）。
- L1 惩罚把年化换手从 7.90x 降至 6.16x，夏普从 0.406 变为 0.409。相对未惩罚 MVO 的夏普差区间为 [−0.032, +0.048]。

---

## Part 4 — 交易执行、厚尾风险与统计推断假设

### 4.1 因果延迟执行（`next_month_close`）

- **市场假设：** 月末风险矩阵、描述变量与限制标记均依赖当月最后一个交易日 `t` 的收盘数据，现实中不可能在同一收盘时刻完成优化并成交。
- **建模决策：** Part 4 实现严格的因果延迟执行回测（[`backtest.py`](../src/sta4020_project/part4/backtest.py) 中的 `run_close_backtest`，由 [`test_delayed_execution.py`](../tests/test_delayed_execution.py) 单元测试验证）：
  1. 在 `t` 月最后交易日收盘后冻结目标权重。
  2. 订单于**次月 `t+1` 的首个交易日收盘**模拟成交（首笔调仓发生在 `2014-12-31` 决策后的 `2015-01-05` 收盘）。
  3. 每个自然月收益严格拆分为两段：成交收盘前的漂移旧仓收益，以及成交收盘至月末的新仓收益。
- **边界：** 由于数据集缺乏日内报单截点与供应商数据发布时间戳，模拟默认月末数据在次月首日收盘集合竞价截点前已就绪。

### 4.2 微观结构摩擦与退市现金结算

- **市场假设：** 调仓日停牌或涨跌停个股无法成交；新进入黑名单的股票不可加仓；交易费用从可用资金中非线性扣除；未能买入的资金滞留为零息现金而非虚拟杠杆。
- **建模决策：**
  - 执行日若标的被 `UNTRADABLE.pkl` 标记或缺失有效收盘价，则**冻结既有持仓**（缺价仅沿用最近有效复权价估值）；新 `BLACKLIST.pkl` 标记禁止增持（`_delayed_rebalance`）。
  - 冻结仓位占用资金，剩余可交易目标只在扣费后资金不足时缩放。闲置现金收益为零。
  - 基准 **单边 10 bp** 手续费由现金直接支付，采用 **Brent 数值求根法**（`scipy.optimize.brentq`，`xtol = 1e-14`）精确求解，并开展 **0 / 10 / 30 / 50 bp** 成本压力测试。
  - 2023 年 5 月决策对应 `300330.SZ` 的残余持仓于 6 月调仓日按供应商退市估值代理作独立现金清算，不计入市场换手。
- **实证证据：** 见 [`execution.csv`](../part4_evaluation/reports/final-reviewed/tables/execution.csv) 与 [`REPORT.md`](../part4_evaluation/reports/final-reviewed/REPORT.md)：
  - 各策略在 `116` 个月中有 `45` 至 `62` 个月存在冻结持仓，受价格漂移与冻结影响，实际执行单票权重最高达 `13.3%–16.7%`（尽管全部目标权重均严格满足 `10%` 上限）。
  - 单边 50 bp 时，MVO 与 1/N 的夏普均约为 0.318。

### 4.3 非正态厚尾收益与序列相关下的统计推断

- **市场假设：** A 股月度组合收益具有显著左偏、肥尾（如 2015 股灾、2018 去杠杆、2022–2024 回撤）与波动率聚集特征。经典高斯夏普检验（如渐近 Memmel $z$ 检验）假设收益独立同分布且服从正态分布，会低估极端尾部损失与采样不确定性。
- **建模决策：** [`metrics.py`](../src/sta4020_project/part4/metrics.py)、[`stats.py`](../src/sta4020_project/part4/stats.py) 与 [`attribution.py`](../src/sta4020_project/part4/attribution.py) 在报告课程要求的五项核心指标（**年化收益率、年化波动率、夏普比率、Calmar 比率、最大回撤**）基础上，系统引入非正态厚尾与序列相关稳健方法：
  1. **历史 95% 预期亏空（Historical ES 95%）：** 对净月度收益最差 `5%` 尾部计算带分位边界分数的平均损失（$T = 116$ 时覆盖 $5.8$ 个月概率质量；Acerbi & Tasche, 2002），并同步报告**最差单月亏损**。
  2. **配对循环块自助法夏普差置信区间：** 对策略与 1/N 的月度净超额收益进行 `4,000` 次配对循环块抽样（种子 `0`），以 **6 个月**为主块长、**3 个月**与 **12 个月**为敏感性块长报告 95% 分位区间，同时保留跨策略相关性与时间序列依赖（呼应 Ledoit & Wolf, 2008 的块自助框架；CSV 中同步保留传统 Memmel $z$/$p$ 值作对照）。
  3. 账本按成交前和成交后分解实现毛主动收益，同时报告目标权重隐含的事前信号倾斜与预测残差。最大回撤包含初始净值。
- **实证证据：**
  - MVO 相比 1/N 的夏普差为 +0.075，6 个月块的 95% 区间为 `[-0.123, +0.268]`。
  - 最大冻结权重出现在 2020-02-03。MVO 与 1/N 分别为 68.5% 与 75.3%。
  - MVO 年化毛主动收益约 3.92 个百分点，其中成交前约 −0.98，成交后约 +4.90。增量交易费约侵蚀 0.69 个百分点。
