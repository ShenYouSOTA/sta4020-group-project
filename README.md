<div align="center">

# STA4020 Final Project

**Forecasting and Allocating Across 50 China A-Shares (Jan 2015 – Aug 2024)**

English | [简体中文](README.zh-CN.md)

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-17465a?logo=python&logoColor=white)](pyproject.toml)
[![uv](https://img.shields.io/badge/env-uv-6e40c9)](https://docs.astral.sh/uv/)
[![Typst](https://img.shields.io/badge/docs-Typst-239dad)](docs/final_report.typ)
[![OOS Window](https://img.shields.io/badge/OOS-116%20months%20%7C%2050%20stocks-2e7d32)](#key-results)
[![Tests](https://img.shields.io/badge/tests-109%20passed-2e7d32)](tests/)

[Deliverables & Previews](#deliverables--previews) · [Key Results](#key-results) · [Market Assumptions](#core-financial-market-assumptions) · [Architecture](#architecture) · [Quick Start](#quick-start) · [Reproduce Final](#reproduce-final-experiment) · [TODO](#todo--known-issues)

</div>

---

End-to-end monthly quantitative equity pipeline built for **CUHK-Shenzhen STA4020**: return forecasting (**Part 1**), Barra-style risk modeling (**Part 2**), constrained portfolio construction (**Part 3**), and out-of-sample evaluation with fat-tail metrics, statistical inference, and attribution (**Part 4**).

## Deliverables & Previews

Click any thumbnail or link below to view the compiled PDFs and specifications directly in GitHub:

| Deliverable | Direct Preview / Doc | Source (Typst) | Notes |
| --- | --- | --- | --- |
| **Final Report** | [Final_Report.pdf](docs/deliverables/Final_Report.pdf) | [final_report.typ](docs/final_report.typ) | 6 sections (2,500–3,000 words) aligned with [Final Report Guideline](docs/STA4020_Final_Report_Guideline_Fall2026.pdf); bound to `final-tail-evaluation` (`manifest.json`) |
| **Presentation Slides** | [Final_Slides.pdf](docs/deliverables/Final_Slides.pdf) | [final_slides.typ](docs/final_slides.typ) | 10-slide 10-minute 16:9 deck aligned with [Final Presentation Guideline](docs/STA4020_Final_Presentation_Guideline_Fall2026.pdf) |
| **Market Assumptions** | [MARKET_ASSUMPTIONS.md](docs/MARKET_ASSUMPTIONS.md) | — | Core financial assumptions, modeling choices & empirical boundaries ([中文](docs/MARKET_ASSUMPTIONS.zh-CN.md)) |
| **Experiment Design** | [FINAL_EXPERIMENT_DESIGN.md](docs/FINAL_EXPERIMENT_DESIGN.md) | — | Pre-registered selection, risk calibration & next-session execution rules |
| **Engineering Plan** | [PLAN.md](docs/PLAN.md) | — | Deadlines, CSV contracts, work breakdown & risks |
| **Course Guidelines** | [Report](docs/STA4020_Final_Report_Guideline_Fall2026.pdf) · [Presentation](docs/STA4020_Final_Presentation_Guideline_Fall2026.pdf) · [Project](docs/STA4020_Final_Project_Guideline_Fall2026.pdf) | — | Official STA4020 Fall 2026 project, report & presentation guidelines |

<table>
  <tr>
    <td width="50%" align="center">
      <a href="docs/deliverables/Final_Report.pdf">
        <img src="docs/previews/report_p1.png" alt="Final Report Page 1 Preview" width="96%" />
      </a>
      <br />
      <strong><a href="docs/deliverables/Final_Report.pdf">Open Final Report (PDF)</a></strong>
    </td>
    <td width="50%" align="center">
      <a href="docs/deliverables/Final_Slides.pdf">
        <img src="docs/previews/slides_p6.png" alt="Final Slides Results Preview" width="96%" />
      </a>
      <br />
      <strong><a href="docs/deliverables/Final_Slides.pdf">Open Presentation Slides (PDF)</a></strong>
    </td>
  </tr>
</table>

<details>
<summary><strong>Preview all 10 presentation slides inline</strong> (click to expand)</summary>

<br />

<table>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf"><img src="docs/previews/slides_p1.png" alt="Slide 1" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf"><img src="docs/previews/slides_p2.png" alt="Slide 2" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf"><img src="docs/previews/slides_p3.png" alt="Slide 3" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf"><img src="docs/previews/slides_p4.png" alt="Slide 4" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf"><img src="docs/previews/slides_p5.png" alt="Slide 5" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf"><img src="docs/previews/slides_p6.png" alt="Slide 6" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf"><img src="docs/previews/slides_p7.png" alt="Slide 7" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf"><img src="docs/previews/slides_p8.png" alt="Slide 8" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf"><img src="docs/previews/slides_p9.png" alt="Slide 9" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf"><img src="docs/previews/slides_p10.png" alt="Slide 10" /></a></td>
  </tr>
</table>

</details>

## Key Results

Canonical `final-tail-evaluation` results across **116 realized months** (Jan 2015 – Aug 2024), **50 fixed A-shares**, **10% single-name cap**, **next-session close fills**, **10 bp/side** cash-funded costs, and frozen suspended holdings:

| Strategy | Net Ann. Return | Ann. Volatility | Sharpe Ratio | Calmar Ratio | Max Drawdown | Monthly ES 95% | Ann. Turnover |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Mean–Variance Optimization** | **10.7%** | 36.0% | **0.398** | **0.205** | -52.0% | **19.7%** | 7.89x |
| **1/N (Eligible Benchmark)** | 7.7% | 34.3% | 0.326 | 0.151 | -51.0% | 20.0% | 1.12x |
| **Risk Parity** | 7.4% | 34.1% | 0.317 | 0.145 | -50.6% | 20.1% | **1.01x** |
| **Black–Litterman** | 7.3% | **33.9%** | 0.316 | 0.154 | **-47.6%** | 20.5% | 4.15x |
| **Global Minimum Variance** | 3.5% | 34.0% | 0.211 | 0.071 | -49.7% | 21.9% | 3.46x |
| **Maximum Diversification** | -3.1% | 37.2% | 0.041 | -0.041 | -74.2% | 21.5% | 2.48x |

> **Inference & Turnover Sensitivity:** MVO's pointwise Sharpe advantage over 1/N is not statistically distinct from zero, with a paired 6-month block-bootstrap 95% Sharpe-difference CI of `[-0.125, +0.267]`. Adding an L1 turnover penalty (`c = 0.001`) cuts MVO turnover from `7.89x` to `6.16x` while lifting net Sharpe (`0.398 -> 0.401`), raising Calmar (`0.205 -> 0.212`), and trimming Monthly ES 95% (`19.67% -> 19.40%`).

<p align="center">
  <img src="docs/previews/wealth.png" alt="Out-of-sample cumulative net wealth" width="82%" />
</p>

## Core Financial Market Assumptions

| Part | Core Market Assumption | Modeling Decision | Empirical Evidence / Boundary |
| --- | --- | --- | --- |
| **Part 1 (Return)** | Cross-sectional A-share alpha is roughly linear in ranked style/technical descriptors, noisy under multiple testing, and subject to reporting lag. | Broad eligible cross-section rank scoring, Benjamini–Yekutieli (`q = 0.1`) screening, and 72-month expanding Fama–MacBeth ridge (`λ = 0.1`); 1-month lagged accounting candidates gated by a pre-registered rule. | Baseline FM delivers mean Rank IC `0.127` (ICIR `0.645`) vs `-0.065` for trailing historical mean; accounting extension (`0.129`) is not promoted. Same 116-month window selects and evaluates; 1-month lag cannot rule out vendor restatements. |
| **Part 2 (Risk)** | A-share co-movement is governed by persistent market/style factors plus weakly correlated idiosyncratic variance, with regime volatility clustering. | Broad-universe Barra-style WLS factor model (up to 800 largest eligible A-shares from 2005-01, 8 styles) with expanding factor covariance and fixed-pool residual variances; compared against narrow factor, sample, and Ledoit–Wolf. | Positive-definite in all `116/116` months (sample covariance fails in 27 months), but expanding covariance over-forecasts 1/N realized vol (`42.0%` vs `34.3%`) and misses short-horizon vol clustering (Ljung–Box `p < 0.001`). |
| **Part 3 (Portfolio)** | Long-only mean–variance utility with single-name caps trades expected alpha against covariance error and rebalance frictions. | Five long-only allocators (`w_i <= 10%`, `λ = 5.0`, BL `τ = 0.05` with uniform prior) restricted to month-end tradable stocks; L1 turnover penalty (`c = 0.001`) tested for MVO. | Signal-driven MVO leads return (`10.7%`) and Sharpe (`0.398`) at `7.89x` turnover; `c = 0.001` cuts turnover to `6.16x` and lifts Sharpe to `0.401`. Risk-only GMV and MaxDiv lag 1/N under high A-share factor co-movement. |
| **Part 4 (Evaluation & Execution)** | Month-end signals cannot fill retroactively at month-end close; A-share suspensions, blacklists, delistings, and linear fees govern net fat-tailed outcomes. | Targets frozen at month-end close and filled at next month's first trading close; 10 bp/side cash-funded fees, frozen unquoted/untradable holdings, zero-yield cash, Monthly ES 95%, and 6-month block-bootstrap CIs. | Linear 10 bp costs omit market impact and daily price limits; vendor release timestamps are absent (assumes month-end data availability before closing-auction cutoff); MVO vs 1/N Sharpe CI `[-0.125, +0.267]` spans zero. |

For the full mathematical specification, institutional rationale, and implementation boundaries, see [docs/MARKET_ASSUMPTIONS.md](docs/MARKET_ASSUMPTIONS.md) ([简体中文](docs/MARKET_ASSUMPTIONS.zh-CN.md)).

## Architecture

The codebase uses a **Shared Kernel + 4 Autonomous Domains** layout enforced by AST import tests ([test_architecture.py](tests/test_architecture.py)). Parts exchange strictly defined CSV contracts and never import each other laterally.

```mermaid
flowchart TD
    P["pipeline/ (checks · sample · final)"]
    P1["Part 1: Return Model<br/>part1_return_model/ · src/.../part1/"]
    P2["Part 2: Risk Model<br/>part2_risk_model/ · src/.../part2/"]
    P3["Part 3: Portfolio Construction<br/>part3_portfolio/Part3.py"]
    P4["Part 4: Evaluation & Attribution<br/>src/.../part4/"]
    S["shared/ (contracts · market_data · descriptors · tradability · config)"]

    P --> P1 & P2 & P3 & P4
    P1 & P2 & P3 & P4 --> S
    P1 -. "P1_Expected_Returns.csv" .-> P3
    P2 -. "P2_Covariance.csv" .-> P3
    P3 -. "Portfolio_Weights.csv" .-> P4
```

### Repository Map

| Path | Role | Owner |
| --- | --- | --- |
| `part1_return_model/` | FM & tree notebooks; see [Part 1 guide](part1_return_model/README.md) | Part 1 |
| `part2_risk_model/` | Vendored Barra-style risk package (`risk_model`); see [PROVENANCE.md](part2_risk_model/PROVENANCE.md) | Part 2 |
| `part3_portfolio/` | Standalone & in-process portfolio CLI (`Part3.py`); see [Part 3 guide](part3_portfolio/README.md) | Part 3 |
| `part4_evaluation/` | Tagged evaluation outputs (`tables/`, `figures/`, `REPORT.md`, untracked) | Part 4 |
| `src/sta4020_project/` | Layered package: `shared/`, `part1/`, `part2/`, `part4/`, `pipeline/` | Shared |
| `artifacts/` | Cross-part CSV contracts (`part1/`, `part2/`, `part3/`, `sample/`) | Shared |
| `data/` | Raw course data (~530 MB + 609 MB descriptors, untracked); see [data/README.md](data/README.md) | Shared |
| `docs/` | Guidelines, market assumptions, plan, Typst sources, PDFs (`deliverables/`) & PNGs (`previews/`) | Shared |
| `tests/` | Unit & AST architecture tests (109 tests total with `part2_risk_model/tests`) | Shared |

## Quick Start

Only [uv](https://docs.astral.sh/uv/) is required (automatically provisions Python ≥ 3.11 from `uv.lock`). Run all commands from the repository root:

```bash
# 1. Clone and sync locked environment
git clone https://github.com/ShenYouSOTA/sta4020-group-project.git
cd sta4020-group-project
uv sync --locked --extra risk --extra final

# 2. Verify tests and end-to-end mock smoke test (no raw data needed)
uv run --locked --extra risk --extra final pytest tests part2_risk_model/tests
uv run sta4020-sample

# 3. Copy course data into data/, then verify data and CSV contracts
uv run sta4020-check-data
uv run sta4020-check-artifacts
```

## Reproduce Final Experiment

Replay the full canonical run (4 covariance estimators, return model selection, sensitivities, risk/style attribution, contract audits, and the `c = 0.001` MVO turnover experiment under `experiments/mvo-turnover/`) into a fresh tag matching `manifest.json`:

```bash
OPENBLAS_NUM_THREADS=1 uv run --locked --extra risk --extra final sta4020-run-final \
  --tag final-tail-evaluation-replay --mvo-turnover-penalty 0.001
```

[docs/final_tables.typ](docs/final_tables.typ) defaults to `tag="final-tail-evaluation"`. Compile PDFs and refresh README previews with [Typst](https://typst.app/) (pass `--input tag=final-tail-evaluation-replay` to bind a custom replay tag):

```bash
# Compile report and slides
typst compile --root . docs/final_report.typ docs/deliverables/Final_Report.pdf
typst compile --root . docs/final_slides.typ docs/deliverables/Final_Slides.pdf

# Refresh PNG previews
typst compile --root . --format png --ppi 120 --pages 1 docs/final_report.typ docs/previews/report_p1.png
typst compile --root . --format png --ppi 120 docs/final_slides.typ 'docs/previews/slides_p{p}.png'
```

<details>
<summary><strong>Step-by-step & custom CLI commands</strong> (click to expand)</summary>

```bash
# Part 1: rebuild FM + lagged accounting forecasts
uv run --locked --extra final sta4020-build-returns --output-dir artifacts/part1/run1

# Part 2: build covariance (--method broad-factor | factor | sample | ledoit-wolf)
uv run --locked --extra risk sta4020-build-risk --method broad-factor --output artifacts/part2/run1.csv

# Part 3: optimize portfolios
uv run python part3_portfolio/Part3.py \
  --covariance artifacts/part2/run1.csv \
  --max-weight 0.10 --weights-only --risk-free-data data/risk_free.csv \
  --output-dir artifacts/part3/run1

# Part 4: validate and evaluate (--cost-sweep '' skips 0/10/30/50 bp table)
uv run sta4020-check-artifacts --weights artifacts/part3/run1/Portfolio_Weights.csv
uv run --extra final sta4020-evaluate --tag run1 --cost-bps 10 --next-month-close \
  --weights artifacts/part3/run1/Portfolio_Weights.csv
```

Pass `--descriptors /path/to/descriptors.pkl` to reuse an unpacked copy of `data/addition/descriptors.zip` (compact subset cache is enabled automatically). Pass `--tradability-data data` to both Part 3 and Part 4 for custom forecast files.

</details>

## Working Agreement

- **Branches & PRs:** One branch per part (`part1/`–`part4/`) merging into `main`; run `pytest`, `sta4020-check-data`, and `sta4020-check-artifacts` before review.
- **Reproducibility:** Keep `data/` and `_incoming/` untracked; write every evaluation run to a fresh tag; quote numbers solely from `part4_evaluation/reports/`.
- **Bilingual Docs:** Keep `*.md` and `*.zh-CN.md` in sync when changing commands, paths, or contracts. Leave upstream `part2_risk_model/` docs untouched.

## TODO & Known Issues

**Completed:** Separated month-end decisions from next-session close fills ([order timing](docs/FINAL_EXPERIMENT_DESIGN.md#order-timing)), required valid fill quotes across all strategies and 1/N ([execution_calendar.py](src/sta4020_project/shared/execution_calendar.py) · [tests](tests/test_delayed_execution.py)), and guarded completed `manifest.json` report directories against overwrites ([report.py](src/sta4020_project/part4/report.py) · [tests](tests/test_report.py)).

Remaining engineering and design items:

- [ ] **P2 · Anchor max drawdown to `1.0`** ([metrics.py](src/sta4020_project/part4/metrics.py), [Part3.py](part3_portfolio/Part3.py)): `[-20%, +10%]` currently reports `0%` instead of `-20%` (full-sample net MDDs are unchanged; 2021 MVO subperiod MDD corrects from `-5.15%` to `-9.50%`).
- [ ] **P2 · Move strict 1-to-1 next-month check into shared contracts** ([contracts.py](src/sta4020_project/shared/contracts.py), [Part3.py](part3_portfolio/Part3.py), [final.py](src/sta4020_project/pipeline/final.py)): catch missing intermediate return months in `audit` before Part 4 fails late.
- [ ] **P2 · Wire `FinalExperimentConfig` downstream**: connect `part1`, `part2`, `bl_tau`, and `cost_sweep` fields directly to pipeline execution.
- [ ] **P2 · Extend 6-cutoff look-ahead replay upstream** ([features.py](src/sta4020_project/part1/features.py), [broad_risk.py](src/sta4020_project/part2/broad_risk.py), [Part3.py](part3_portfolio/Part3.py)): extend Part 4's future-return perturbation test to feature, covariance, and weight generation.
- [ ] **Design · Separate model selection from final holdout & audit restatements** ([final.py](src/sta4020_project/pipeline/final.py), [final_report.typ](docs/final_report.typ)): current 116-month window handles both forecast selection and reporting, and a 1-month lag cannot rule out vendor restatement back-filling ([CFA Institute](https://rpc.cfainstitute.org/-/media/documents/article/rf-brief/investment-model-validation.pdf)).
