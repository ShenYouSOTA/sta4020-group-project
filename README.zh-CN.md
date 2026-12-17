<div align="center">

# STA4020 期末小组项目

**50 只中国 A 股的月度收益预测与组合配置（2015 年 1 月 – 2024 年 8 月）**

[English](README.md) | 简体中文

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-17465a?logo=python&logoColor=white)](pyproject.toml)
[![uv](https://img.shields.io/badge/env-uv-6e40c9)](https://docs.astral.sh/uv/)
[![Typst](https://img.shields.io/badge/docs-Typst-239dad)](docs/final_report.typ)
[![OOS Window](https://img.shields.io/badge/OOS-116%20个月%20%7C%2050%20只股票-2e7d32)](#核心结果)
[![Tests](https://img.shields.io/badge/tests-122%20passed-2e7d32)](tests/)

[报告与 PPT 预览](#报告与-ppt-预览) · [核心结果](#核心结果) · [金融市场假设](#核心金融市场假设) · [项目架构](#项目架构) · [快速开始](#快速开始) · [复现期末实验](#复现期末实验) · [待办清单](#待办与已知问题todo)

</div>

---

> **第 4 组期末报告终稿（[PDF](docs/STA4020_Group4_Report.pdf) · [DOCX](docs/STA4020_Group4_Report.docx)）** 已对齐动态宽样本 Barra 与回归树回放结果（`tree-report-aligned`）。Fama–MacBeth 与回归树两组 Barra 更新对照说明见 [docs/barra/README.md](docs/barra/README.md)。

**香港中文大学（深圳）STA4020** 端到端月度量化权益研究流程，包含四个自治部分：预期收益预测（**Part 1**）、Barra 风格风险模型（**Part 2**）、约束投资组合构建（**Part 3**）以及样本外肥尾评估、统计检验与归因分析（**Part 4**）。

## 报告与 PPT 预览

点击下方缩略图或链接，可在 GitHub 中直接在线预览编译好的 PDF 报告、演示文稿与项目规范：

| 交付物 | 在线预览 / 文档 | 源文件 | 说明 |
| --- | --- | --- | --- |
| **期末报告（第 4 组 Tree 对齐终稿）** | [STA4020_Group4_Report.pdf](docs/STA4020_Group4_Report.pdf) | [STA4020_Group4_Report.docx](docs/STA4020_Group4_Report.docx) | 最终 6 节报告（约 2,670 词，9 页，4 图 3 表），绑定 `tree-report-aligned`（GBDT + 动态宽样本 Barra） |
| **汇报 PPT** | [Final_Slides.pdf](docs/deliverables/Final_Slides.pdf) | 组内提供 | 第 4 组共用的 19 页 PDF，与[回归树分支](https://github.com/ShenYouSOTA/sta4020-group-project/tree/tree_analysis)口径一致 |
| **早期 FM 报告（Typst）** | [Final_Report.pdf](docs/deliverables/Final_Report.pdf) | [final_report.typ](docs/final_report.typ) | 早期 Fama–MacBeth 版本报告，绑定 `final-reviewed`（`manifest.json`） |
| **Barra 更新与复现补丁** | [docs/barra/README.md](docs/barra/README.md) | [tree.patch](docs/barra/tree.patch) | FM 与回归树两组 Barra 汇总对比与复现补丁 |
| **金融市场假设** | [MARKET_ASSUMPTIONS.zh-CN.md](docs/MARKET_ASSUMPTIONS.zh-CN.md) | — | Part 1–4 核心金融市场假设、建模决策与实证边界（[English](docs/MARKET_ASSUMPTIONS.md)） |
| **期末实验设计** | [FINAL_EXPERIMENT_DESIGN.md](docs/FINAL_EXPERIMENT_DESIGN.md) | — | 按时间切分的模型选择、风险校准与次期首日收盘成交规则 |
| **工程计划** | [PLAN.zh-CN.md](docs/PLAN.zh-CN.md) | — | 截止时间、CSV 产物契约、任务拆解与风险清单 |
| **课程官方指南** | [报告指南](docs/STA4020_Final_Report_Guideline_Fall2026.pdf) · [汇报指南](docs/STA4020_Final_Presentation_Guideline_Fall2026.pdf) · [项目指南](docs/STA4020_Final_Project_Guideline_Fall2026.pdf) | — | STA4020 Fall 2026 官方项目、报告与汇报评分规范 |

<table>
  <tr>
    <td width="50%" align="center">
      <a href="docs/STA4020_Group4_Report.pdf">
        <img src="docs/previews/group4_report_p1.png" alt="第 4 组期末报告首页预览" width="96%" />
      </a>
      <br />
      <strong><a href="docs/STA4020_Group4_Report.pdf">查看期末报告（PDF）</a></strong>
    </td>
    <td width="50%" align="center">
      <a href="docs/deliverables/Final_Slides.pdf">
        <img src="docs/previews/slides_p15.png" alt="汇报 PPT 结果页预览" width="96%" />
      </a>
      <br />
      <strong><a href="docs/deliverables/Final_Slides.pdf">查看汇报 PPT（PDF）</a></strong>
    </td>
  </tr>
</table>

<details>
<summary><strong>展开全部 19 页演示文稿</strong></summary>

<table>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=1"><img src="docs/previews/slides_p1.png" alt="第 1 页" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=2"><img src="docs/previews/slides_p2.png" alt="第 2 页" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=3"><img src="docs/previews/slides_p3.png" alt="第 3 页" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=4"><img src="docs/previews/slides_p4.png" alt="第 4 页" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=5"><img src="docs/previews/slides_p5.png" alt="第 5 页" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=6"><img src="docs/previews/slides_p6.png" alt="第 6 页" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=7"><img src="docs/previews/slides_p7.png" alt="第 7 页" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=8"><img src="docs/previews/slides_p8.png" alt="第 8 页" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=9"><img src="docs/previews/slides_p9.png" alt="第 9 页" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=10"><img src="docs/previews/slides_p10.png" alt="第 10 页" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=11"><img src="docs/previews/slides_p11.png" alt="第 11 页" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=12"><img src="docs/previews/slides_p12.png" alt="第 12 页" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=13"><img src="docs/previews/slides_p13.png" alt="第 13 页" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=14"><img src="docs/previews/slides_p14.png" alt="第 14 页" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=15"><img src="docs/previews/slides_p15.png" alt="第 15 页" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=16"><img src="docs/previews/slides_p16.png" alt="第 16 页" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=17"><img src="docs/previews/slides_p17.png" alt="第 17 页" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=18"><img src="docs/previews/slides_p18.png" alt="第 18 页" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=19"><img src="docs/previews/slides_p19.png" alt="第 19 页" /></a></td>
  </tr>
</table>

</details>

## 核心结果

第 4 组期末报告终稿实测结果（`tree-report-aligned`：**GBDT 回归树预测 + 动态宽样本 Barra 风险模型**），覆盖 **116 个样本外实现月份**（2015-01 至 2024-08）、**50 只固定 A 股**、**10% 单股权重上限**、**次月首个交易日收盘成交**、**单边 10 bp** 现金扣费及停牌冻结规则：

| 策略 | 净年化收益 | 年化波动率 | 夏普比率 | 相对 1/N 夏普差 [95% CI] | 最大回撤 | 月度 ES 95% | 年化换手 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **均值方差优化（MVO）** | **15.56%** | 34.38% | **0.528** | `+0.250 [0.046, 0.472]` | -46.58% | 18.37% | 9.06× |
| **Tree Top-25（等权基线）** | **13.20%** | 33.73% | **0.469** | `+0.192 [0.080, 0.310]` | -49.10% | 17.32% | 6.20× |
| **Black–Litterman** | 7.58% | 31.32% | 0.321 | `+0.043 [-0.161, 0.272]` | -49.99% | 17.75% | 5.85× |
| **风险平价（Risk Parity）** | 6.23% | 32.12% | 0.281 | `+0.004 [-0.023, 0.030]` | -56.14% | 18.41% | 1.17× |
| **Eligible 1/N（等权基准）** | 6.08% | 32.55% | 0.278 | 基准 | -55.74% | 18.73% | 1.16× |
| **全局最小方差（GMV）** | 3.28% | 30.25% | 0.188 | `-0.090 [-0.335, 0.182]` | -59.58% | 17.26% | 4.17× |
| **最大分散化（MaxDiv）** | -4.50% | 35.34% | -0.014 | `-0.292 [-0.522, -0.098]` | -73.71% | 20.96% | 5.02× |

MVO 相对 Tree Top-25 的夏普差（`+0.058`，95% CI `[-0.125, 0.240]`）在统计上尚未显著拉开；对 MVO 引入 L1 换手惩罚（`c = 0.001`）可将年化双向换手由 `9.06×` 降至 `7.44×`，净夏普微升至 `0.532`。

<p align="center">
  <img src="docs/previews/tree_wealth_drawdown.png" alt="样本外净值曲线与动态回撤" width="84%" />
</p>

<details>
<summary><strong>早期 Fama–MacBeth <code>final-reviewed</code> 对照表</strong>（点击展开）</summary>

| 策略 | 净年化收益 | 年化波动率 | 夏普比率 | 卡玛比率 | 最大回撤 | 月度 ES 95% | 年化换手 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **均值方差优化（MVO）** | 11.0% | 36.0% | 0.406 | 0.211 | -52.1% | 19.7% | 7.90× |
| **1/N（可交易等权基准）** | 7.9% | 34.4% | 0.331 | 0.155 | -51.0% | 20.2% | 1.08× |
| **风险平价（Risk Parity）** | 7.5% | 34.2% | 0.322 | 0.149 | -50.7% | 20.2% | 0.97× |
| **Black–Litterman** | 7.7% | 33.9% | 0.325 | 0.161 | -47.6% | 20.5% | 4.14× |
| **全局最小方差（GMV）** | 3.8% | 34.0% | 0.218 | 0.075 | -49.9% | 22.0% | 3.43× |
| **最大分散化** | -2.8% | 37.3% | 0.049 | -0.038 | -73.5% | 21.5% | 2.45× |

</details>

## 核心金融市场假设

| 模块 | 核心金融市场假设 | 建模决策 | 实证证据与边界 |
| --- | --- | --- | --- |
| **Part 1（收益预测）** | A 股短周期横截面超额收益受流动性、波动率与收益特征的非线性交互驱动，并面临多重检验噪声。 | 宽样本可交易截面排序打分、Benjamini–Yekutieli（`q = 0.1`）筛选与 72 个月滚动 FM 岭回归（`λ = 0.1`）及梯度提升回归树（GBDT）对照。 | 回归树初始筛选 Rank IC（`0.1419` vs. `0.1288`）与净年化（`12.36%` vs. `12.08%`）均占优；2014 年末固定选股与供应商历史版本仍待核实。 |
| **Part 2（风险模型）** | A 股联动主要由持续的市场与风格共同因子驱动、叠加弱相关特质方差，并存在肥尾与波动聚集。 | 宽样本 Barra WLS 因子模型（2005-01 起最多 800 只大市值 A 股、8 个风格因子），配合特征因子调整与 Student-*t* GARCH(1,1) 动态因子与特质波动率。 | 宽样本 Barra 全部 116 期正定，全窗口匹配 QLIKE 5/5 胜出，同期固定目标 `1/N` 预测与实现波动率为 `36.41%` 对 `34.55%`。 |
| **Part 3（组合构建）** | 纯多头均值方差效用与单股集中度上限能够在预期 Alpha、协方差估计误差与调仓摩擦之间取得权衡。 | 构建 5 种纯多头约束配置器（`w_i <= 10%`、`λ = 5.0`、BL 均匀/市值先验），仅在月末可交易股票池内优化；对 MVO 做 `c = 0.001` L1 换手惩罚对照。 | 净夏普分别为 MVO `0.528`、Tree Top-25 `0.469`、`1/N` `0.278`；除 MaxDiv 外共同因子方差占比达 `90%–94%`。 |
| **Part 4（评估与执行）** | 月末信号无法回溯至当月收盘成交；A 股停牌、跌停、黑名单与交易成本显著塑造净收益与肥尾风险。 | 月末收盘冻结目标权重并在次月首个交易日收盘模拟成交；单边 10 bp 现金扣费、缺价/停牌冻结持仓、闲置现金零收益，结合月度 ES 95% 与 6 个月分块自助法检验。 | 116 期中有 `53–65` 期出现冻结持仓（2020-02-03 峰值达 `44.6%–58.1%` NAV）；公告时间戳与非线性冲击成本数据缺失。 |

完整的数学公式推导、制度背景与实现边界请见 [docs/MARKET_ASSUMPTIONS.zh-CN.md](docs/MARKET_ASSUMPTIONS.zh-CN.md)（[English](docs/MARKET_ASSUMPTIONS.md)）。

## 项目架构

采用**「极薄共享内核 + 四个自治域」**分层设计，由 AST 边界测试（[test_architecture.py](tests/test_architecture.py)）自动守护。四部分之间严禁横向代码依赖，仅通过标准化 CSV 契约交接：

```mermaid
flowchart TD
    P["pipeline/（检查 · 冒烟 · 期末编排）"]
    P1["Part 1：收益预测<br/>part1_return_model/ · src/.../part1/"]
    P2["Part 2：风险模型<br/>part2_risk_model/ · src/.../part2/"]
    P3["Part 3：组合构建<br/>part3_portfolio/Part3.py"]
    P4["Part 4：绩效评估与归因<br/>src/.../part4/"]
    S["shared/（contracts · market_data · descriptors · tradability · config）"]

    P --> P1 & P2 & P3 & P4
    P1 & P2 & P3 & P4 --> S
    P1 -. "P1_Expected_Returns.csv" .-> P3
    P2 -. "P2_Covariance.csv" .-> P3
    P3 -. "Portfolio_Weights.csv" .-> P4
```

### 目录一览

| 路径 | 用途 | 负责人 |
| --- | --- | --- |
| `part1_return_model/` | FM 与树模型 notebook；见 [Part 1 指南](part1_return_model/README.md) | Part 1 |
| `part2_risk_model/` | 随仓库附带的 Barra 风格风险包（`risk_model`）；见 [PROVENANCE.md](part2_risk_model/PROVENANCE.md) | Part 2 |
| `part3_portfolio/` | 组合构建 CLI（`Part3.py`），支持独立运行与进程内调用；见 [Part 3 指南](part3_portfolio/README.zh-CN.md) | Part 3 |
| `part4_evaluation/` | 按标签存放的评估报告（`tables/`、`figures/`、`REPORT.md`，不提交） | Part 4 |
| `src/sta4020_project/` | 分层包：`shared/`、`part1/`、`part2/`、`part4/`、`pipeline/` | 共享 |
| `artifacts/` | 跨部分 CSV 产物（`part1/`、`part2/`、`part3/`、`sample/`） | 共享 |
| `data/` | 原始课程数据（约 530 MB + 609 MB 描述变量，不提交）；见[数据说明](data/README.zh-CN.md) | 共享 |
| `docs/` | 官方指南、市场假设、计划、Typst 源码、编译成品（`deliverables/`）与预览图（`previews/`） | 共享 |
| `tests/` | 单元测试与 AST 架构边界测试（与 `part2_risk_model/tests` 共 122 项） | 共享 |

## 快速开始

仅需安装 [uv](https://docs.astral.sh/uv/)（自动按 [uv.lock](uv.lock) 获取 Python ≥ 3.11 并同步依赖），所有命令从仓库根目录执行：

```bash
# 1. 克隆仓库并同步锁定环境
git clone https://github.com/ShenYouSOTA/sta4020-group-project.git
cd sta4020-group-project
uv sync --locked --extra risk --extra final

# 2. 运行单元测试与模拟数据端到端冒烟测试（无需原始数据）
uv run --locked --extra risk --extra final pytest tests part2_risk_model/tests
uv run sta4020-sample

# 3. 将课程数据复制到 data/ 后，校验数据与 CSV 契约
uv run sta4020-check-data
uv run sta4020-check-artifacts
```

## 复现期末实验

一键重放与 `manifest.json` 一致的完整规范实验（含 4 种协方差估计、收益模型筛选、参数敏感性、风险/风格归因、契约门禁审计，以及 `experiments/mvo-turnover/` 下的 `c = 0.001` MVO 换手惩罚对照）：

```bash
OPENBLAS_NUM_THREADS=1 uv run --locked --extra risk --extra final sta4020-run-final \
  --tag final-reviewed-replay --mvo-turnover-penalty 0.001
```

[docs/final_tables.typ](docs/final_tables.typ) 默认绑定 `tag="final-reviewed"`。使用 [Typst](https://typst.app/) 重新编译报告并刷新报告预览图（切换到重放标签可追加 `--input tag=final-reviewed-replay`）：

```bash
# 编译报告
typst compile --root . docs/final_report.typ docs/deliverables/Final_Report.pdf

# 刷新 PNG 预览图
typst compile --root . --format png --ppi 120 --pages 1 docs/final_report.typ docs/previews/report_p1.png
```

<details>
<summary><strong>分步运行与自定义参数命令</strong>（点击展开）</summary>

```bash
# Part 1：复现 FM 与滞后会计扩展预测
uv run --locked --extra final sta4020-build-returns --output-dir artifacts/part1/run1

# Part 2：构建协方差（--method broad-factor | factor | sample | ledoit-wolf）
uv run --locked --extra risk sta4020-build-risk --method broad-factor --output artifacts/part2/run1.csv

# Part 3：构建组合权重
uv run python part3_portfolio/Part3.py \
  --covariance artifacts/part2/run1.csv \
  --max-weight 0.10 --weights-only --risk-free-data data/risk_free.csv \
  --output-dir artifacts/part3/run1

# Part 4：校验与评估（传入 --cost-sweep '' 可跳过 0/10/30/50 bp 敏感性表）
uv run sta4020-check-artifacts --covariance artifacts/part2/run1.csv \
  --weights artifacts/part3/run1/Portfolio_Weights.csv
uv run --extra final sta4020-evaluate --tag run1 --cost-bps 10 --next-month-close \
  --weights artifacts/part3/run1/Portfolio_Weights.csv
```

若已有解压后的描述变量文件，可传入 `--descriptors /path/to/descriptors.pkl`（内置紧凑子集缓存会自动复用）。使用自定义预测文件时，在 Part 3 与 Part 4 同时传入 `--tradability-data data`。

Broad Barra 预测使用截至最后决策月的数据。事后归因需要末期已实现因子收益时，传入 `--include-next-realization`。正式评估流程会自动设置该参数。

</details>

## 协作约定

- **分支与审查：** 按部分建立独立分支（`part1/`–`part4/`）并经 PR 合入 `main`；提审前运行 `pytest`、`sta4020-check-data` 与 `sta4020-check-artifacts`。
- **可复现性：** 不提交 `data/` 与 `_incoming/`；每次评估写入独立运行标签目录；报告引用数值仅取自 `part4_evaluation/reports/`。
- **双语文档：** 修改命令、路径或契约时同步更新 `*.md` 与 `*.zh-CN.md`；上游 `part2_risk_model/` 文档保持原样。

## 待办与已知问题（TODO）

**已完成：** 分离月末决策与次月首个交易日收盘成交（[下单时间规则](docs/FINAL_EXPERIMENT_DESIGN.md#4-order-timing--delayed-execution-next_month_close)），对全部策略与 1/N 强制校验成交日有效报价（[执行日历](src/sta4020_project/shared/execution_calendar.py) · [测试](tests/test_delayed_execution.py)），并保护已含 `manifest.json` 的报告目录不被覆盖（[保护逻辑](src/sta4020_project/part4/report.py) · [回归测试](tests/test_report.py)）。

其余待办工程与实验设计事项：

- [ ] **P2 · 将严格次月日期校验下沉至共享契约**（[contracts.py](src/sta4020_project/shared/contracts.py)、[Part3.py](part3_portfolio/Part3.py)、[final.py](src/sta4020_project/pipeline/final.py)）：在 `audit` 阶段提前拦截缺失中间月份收益导致的重复映射，避免 Part 4 晚报错。
- [ ] **P2 · 让 `FinalExperimentConfig` 实际驱动下游计算**：将配置中的 `part1`、`part2` 与 `cost_sweep` 接入对应计算流程。
- [ ] **P2 · 将 6 截点前视重放扩展至上游全链路**（[features.py](src/sta4020_project/part1/features.py)、[broad_risk.py](src/sta4020_project/part2/broad_risk.py)、[Part3.py](part3_portfolio/Part3.py)）：将 Part 4 的未来收益替换检查延伸至特征、协方差与权重生成。
- [ ] **实验设计 · 核查公告时间与财报历史版本。** 当前回顾性时间留出隔离了选择期，独立的新样本与供应商原始历史版本仍待核查。
