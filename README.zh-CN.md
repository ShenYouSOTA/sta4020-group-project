<div align="center">

# STA4020 期末小组项目

**50 只中国 A 股的月度收益预测与组合配置（2015 年 1 月 – 2024 年 8 月）**

[English](README.md) | 简体中文

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-17465a?logo=python&logoColor=white)](pyproject.toml)
[![uv](https://img.shields.io/badge/env-uv-6e40c9)](https://docs.astral.sh/uv/)
[![Typst](https://img.shields.io/badge/docs-Typst-239dad)](docs/final_report.typ)
[![OOS Window](https://img.shields.io/badge/OOS-116%20个月%20%7C%2050%20只股票-2e7d32)](#核心结果)
[![Tests](https://img.shields.io/badge/tests-114%20passed-2e7d32)](tests/)

[报告与 PPT 预览](#报告与-ppt-预览) · [核心结果](#核心结果) · [金融市场假设](#核心金融市场假设) · [项目架构](#项目架构) · [快速开始](#快速开始) · [复现期末实验](#复现期末实验) · [待办清单](#待办与已知问题todo)

</div>

---

> **[Barra 更新结果及文档修订建议](docs/barra/README.md)** 涵盖 Fama–MacBeth 和回归树两组实验。下方表格、PDF 和预览图仍对应原来的 `final-reviewed` 版本。

**香港中文大学（深圳）STA4020** 端到端月度量化权益研究流程，包含四个自治部分：预期收益预测（**Part 1**）、Barra 风格风险模型（**Part 2**）、约束投资组合构建（**Part 3**）以及样本外肥尾评估、统计检验与归因分析（**Part 4**）。

## 报告与 PPT 预览

点击下方缩略图或链接，可在 GitHub 中直接在线预览编译好的 PDF 报告、演示文稿与项目规范：

| 交付物 | 在线预览 / 文档 | Typst 源码 | 说明 |
| --- | --- | --- | --- |
| **期末报告** | [Final_Report.pdf](docs/deliverables/Final_Report.pdf) | [final_report.typ](docs/final_report.typ) | 完整 6 节（2,500–3,000 词），对齐[期末报告指南](docs/STA4020_Final_Report_Guideline_Fall2026.pdf)，绑定 `final-reviewed`（`manifest.json`） |
| **汇报 PPT** | [Final_Slides.pdf](docs/deliverables/Final_Slides.pdf) | 组内提供 | 第 4 组共用的 19 页 PDF。第 3、4 部分展示 [回归树分支](https://github.com/ShenYouSOTA/sta4020-group-project/tree/tree_analysis) 的结果。本分支下方的结果使用 Fama–MacBeth。 |
| **金融市场假设** | [MARKET_ASSUMPTIONS.zh-CN.md](docs/MARKET_ASSUMPTIONS.zh-CN.md) | — | Part 1–4 核心金融市场假设、建模决策与实证边界（[English](docs/MARKET_ASSUMPTIONS.md)） |
| **期末实验设计** | [FINAL_EXPERIMENT_DESIGN.md](docs/FINAL_EXPERIMENT_DESIGN.md) | — | 按时间切分的模型选择、风险校准与次期首日收盘成交规则 |
| **工程计划** | [PLAN.zh-CN.md](docs/PLAN.zh-CN.md) | — | 截止时间、CSV 产物契约、任务拆解与风险清单 |
| **课程官方指南** | [报告指南](docs/STA4020_Final_Report_Guideline_Fall2026.pdf) · [汇报指南](docs/STA4020_Final_Presentation_Guideline_Fall2026.pdf) · [项目指南](docs/STA4020_Final_Project_Guideline_Fall2026.pdf) | — | STA4020 Fall 2026 官方项目、报告与汇报评分规范 |

<table>
  <tr>
    <td width="50%" align="center">
      <a href="docs/deliverables/Final_Report.pdf">
        <img src="docs/previews/report_p1.png" alt="期末报告首页预览" width="96%" />
      </a>
      <br />
      <strong><a href="docs/deliverables/Final_Report.pdf">查看期末报告（PDF）</a></strong>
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

采用规范结果 `final-reviewed`，覆盖 **116 个样本外实现月份**（2015-01 至 2024-08）、**50 只固定 A 股**、**10% 单股权重上限**、**次月首个交易日收盘成交**、**单边 10 bp** 现金扣费及停牌冻结规则：

| 策略 | 净年化收益 | 年化波动率 | 夏普比率 | 卡玛比率 | 最大回撤 | 月度 ES 95% | 年化换手 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **均值方差优化（MVO）** | 11.0% | 36.0% | 0.406 | 0.211 | -52.1% | 19.7% | 7.90x |
| **1/N（可交易等权基准）** | 7.9% | 34.4% | 0.331 | 0.155 | -51.0% | 20.2% | 1.08x |
| **风险平价（Risk Parity）** | 7.5% | 34.2% | 0.322 | 0.149 | -50.7% | 20.2% | 0.97x |
| **Black–Litterman** | 7.7% | 33.9% | 0.325 | 0.161 | -47.6% | 20.5% | 4.14x |
| **全局最小方差（GMV）** | 3.8% | 34.0% | 0.218 | 0.075 | -49.9% | 22.0% | 3.43x |
| **最大分散化** | -2.8% | 37.3% | 0.049 | -0.038 | -73.5% | 21.5% | 2.45x |

MVO 相对 1/N 的夏普差 95% 区间为 `[-0.123, +0.268]`。L1 惩罚将年化成交额从 `7.90x` 降至 `6.16x`。同信号探索性对照中，FM 前 25 与前 20 等权的夏普分别为 `0.460` 和 `0.543`，两者相对 MVO 的区间均跨零。

<p align="center">
  <img src="docs/previews/wealth.png" alt="样本外净值曲线" width="82%" />
</p>

## 核心金融市场假设

| 模块 | 核心金融市场假设 | 建模决策 | 实证证据与边界 |
| --- | --- | --- | --- |
| **Part 1（收益预测）** | A 股短周期横截面超额收益与排序后的量价/财务特征近似线性相关，但面临多重检验噪声与财报披露滞后。 | 宽样本可交易截面排序打分、Benjamini–Yekutieli（`q = 0.1`）筛选与 72 个月滚动 Fama–MacBeth 岭回归（`λ = 0.1`）；1 个月滞后财务扩展因子按时间切分验证。 | 主表固定 11 候选 FM。前 56 个月的财报晋级规则保留 FM，后 60 个月用于回顾性检验。供应商历史版本仍待核实。 |
| **Part 2（风险模型）** | A 股联动主要由持续的市场与风格共同因子驱动、叠加弱相关特质方差，但市场波动存在时变聚集。 | 宽样本 Barra 风格 WLS 因子模型（2005-01 起最多 800 只大市值可交易 A 股、8 个风格因子），配合扩张期因子协方差与固定池特质方差；与窄因子、样本协方差、Ledoit–Wolf 横向对照。 | 模型 B 全部 116 期正定，同期固定目标 1/N 的预测与实现年化波动率为 42.3% 和 35.6%。 |
| **Part 3（组合构建）** | 纯多头均值方差效用与单股集中度上限能够在预期 Alpha、协方差估计误差与调仓摩擦之间取得权衡。 | 构建 5 种纯多头约束配置器（`w_i <= 10%`、`λ = 5.0`、BL 均匀先验），仅在月末可交易股票池内优化；对 MVO 做 `c = 0.001` L1 换手惩罚对照。 | MVO 相对 1/N 的净夏普为 0.406 对 0.331。排序等权是额外的同信号对照。 |
| **Part 4（评估与执行）** | 月末信号无法回溯至当月收盘成交；A 股停牌、黑名单、退市与线性交易成本显著塑造净收益与肥尾风险。 | 月末收盘冻结目标权重并在次月首个交易日收盘模拟成交；单边 10 bp 现金扣费、缺价/停牌冻结持仓、闲置现金零收益，结合月度 ES 95% 与 6 个月分块自助法检验。 | 资金不足才缩放可交易目标，回撤纳入期初净值。供应商发布时间和实际成交量未知。MVO 夏普差区间为 `[-0.123, +0.268]`。 |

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
| `tests/` | 单元测试与 AST 架构边界测试（与 `part2_risk_model/tests` 共 114 项） | 共享 |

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
uv run sta4020-check-artifacts --weights artifacts/part3/run1/Portfolio_Weights.csv
uv run --extra final sta4020-evaluate --tag run1 --cost-bps 10 --next-month-close \
  --weights artifacts/part3/run1/Portfolio_Weights.csv
```

若已有解压后的描述变量文件，可传入 `--descriptors /path/to/descriptors.pkl`（内置紧凑子集缓存会自动复用）。使用自定义预测文件时，在 Part 3 与 Part 4 同时传入 `--tradability-data data`。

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
