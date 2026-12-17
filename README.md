<div align="center">

# STA4020 Final Project

**Forecasting and Allocating Across 50 China A-Shares (Jan 2015 – Aug 2024)**

English | [简体中文](README.zh-CN.md)

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-17465a?logo=python&logoColor=white)](pyproject.toml)
[![uv](https://img.shields.io/badge/env-uv-6e40c9)](https://docs.astral.sh/uv/)
[![Typst](https://img.shields.io/badge/docs-Typst-239dad)](docs/final_report.typ)
[![OOS Window](https://img.shields.io/badge/OOS-116%20months%20%7C%2050%20stocks-2e7d32)](#key-results)
[![Tests](https://img.shields.io/badge/tests-122%20passed-2e7d32)](tests/)

[Deliverables & Previews](#deliverables--previews) · [Key Results](#key-results) · [Market Assumptions](#core-financial-market-assumptions) · [Architecture](#architecture) · [Quick Start](#quick-start) · [Reproduce Final](#reproduce-final-experiment) · [TODO](#todo--known-issues)

</div>

---

> **Final Group 4 Report ([PDF](docs/STA4020_Group4_Report.pdf) · [DOCX](docs/STA4020_Group4_Report.docx))** is aligned with the dynamic broad-universe Barra + regression-tree replay (`tree-report-aligned`). See [docs/barra/README.md](docs/barra/README.md) for both Fama–MacBeth and regression-tree Barra comparison notes.

End-to-end monthly quantitative equity pipeline built for **CUHK-Shenzhen STA4020**: return forecasting (**Part 1**), Barra-style risk modeling (**Part 2**), constrained portfolio construction (**Part 3**), and out-of-sample evaluation with fat-tail metrics, statistical inference, and attribution (**Part 4**).

## Deliverables & Previews

Click any thumbnail or link below to view the compiled PDFs and specifications directly in GitHub:

| Deliverable | Direct Preview / Doc | Source | Notes |
| --- | --- | --- | --- |
| **Final Report (Group 4, Tree-Aligned)** | [STA4020_Group4_Report.pdf](docs/STA4020_Group4_Report.pdf) | [STA4020_Group4_Report.docx](docs/STA4020_Group4_Report.docx) | Final 6-section Group 4 report (~2,670 words, 9 pages, 4 figures, 3 tables) bound to `tree-report-aligned` (GBDT + dynamic broad Barra) |
| **Presentation Slides** | [Final_Slides.pdf](docs/deliverables/Final_Slides.pdf) | Group PDF | Shared 19-page Group 4 deck aligned with the [tree analysis](https://github.com/ShenYouSOTA/sta4020-group-project/tree/tree_analysis) |
| **Earlier FM Report (Typst)** | [Final_Report.pdf](docs/deliverables/Final_Report.pdf) | [final_report.typ](docs/final_report.typ) | Earlier Fama–MacBeth-only Typst report bound to `final-reviewed` (`manifest.json`) |
| **Barra Update Notes** | [docs/barra/README.md](docs/barra/README.md) | [tree.patch](docs/barra/tree.patch) | Aggregate FM & Tree Barra replay comparisons and reproduction patch |
| **Market Assumptions** | [MARKET_ASSUMPTIONS.md](docs/MARKET_ASSUMPTIONS.md) | — | Core financial assumptions, modeling choices & empirical boundaries ([中文](docs/MARKET_ASSUMPTIONS.zh-CN.md)) |
| **Experiment Design** | [FINAL_EXPERIMENT_DESIGN.md](docs/FINAL_EXPERIMENT_DESIGN.md) | — | Chronological model selection, risk calibration & next-session execution rules |
| **Engineering Plan** | [PLAN.md](docs/PLAN.md) | — | Deadlines, CSV contracts, work breakdown & risks |
| **Course Guidelines** | [Report](docs/STA4020_Final_Report_Guideline_Fall2026.pdf) · [Presentation](docs/STA4020_Final_Presentation_Guideline_Fall2026.pdf) · [Project](docs/STA4020_Final_Project_Guideline_Fall2026.pdf) | — | Official STA4020 Fall 2026 project, report & presentation guidelines |

<table>
  <tr>
    <td width="50%" align="center">
      <a href="docs/STA4020_Group4_Report.pdf">
        <img src="docs/previews/group4_report_p1.png" alt="Final Group 4 Report Page 1 Preview" width="96%" />
      </a>
      <br />
      <strong><a href="docs/STA4020_Group4_Report.pdf">Open Final Report (PDF)</a></strong>
    </td>
    <td width="50%" align="center">
      <a href="docs/deliverables/Final_Slides.pdf">
        <img src="docs/previews/slides_p15.png" alt="Final Slides Results Preview" width="96%" />
      </a>
      <br />
      <strong><a href="docs/deliverables/Final_Slides.pdf">Open Presentation Slides (PDF)</a></strong>
    </td>
  </tr>
</table>

<details>
<summary><strong>Preview all 19 slides</strong></summary>

<table>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=1"><img src="docs/previews/slides_p1.png" alt="Slide 1" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=2"><img src="docs/previews/slides_p2.png" alt="Slide 2" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=3"><img src="docs/previews/slides_p3.png" alt="Slide 3" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=4"><img src="docs/previews/slides_p4.png" alt="Slide 4" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=5"><img src="docs/previews/slides_p5.png" alt="Slide 5" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=6"><img src="docs/previews/slides_p6.png" alt="Slide 6" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=7"><img src="docs/previews/slides_p7.png" alt="Slide 7" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=8"><img src="docs/previews/slides_p8.png" alt="Slide 8" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=9"><img src="docs/previews/slides_p9.png" alt="Slide 9" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=10"><img src="docs/previews/slides_p10.png" alt="Slide 10" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=11"><img src="docs/previews/slides_p11.png" alt="Slide 11" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=12"><img src="docs/previews/slides_p12.png" alt="Slide 12" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=13"><img src="docs/previews/slides_p13.png" alt="Slide 13" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=14"><img src="docs/previews/slides_p14.png" alt="Slide 14" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=15"><img src="docs/previews/slides_p15.png" alt="Slide 15" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=16"><img src="docs/previews/slides_p16.png" alt="Slide 16" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=17"><img src="docs/previews/slides_p17.png" alt="Slide 17" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=18"><img src="docs/previews/slides_p18.png" alt="Slide 18" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=19"><img src="docs/previews/slides_p19.png" alt="Slide 19" /></a></td>
  </tr>
</table>

</details>

## Key Results

Final Group 4 report results (`tree-report-aligned`: **GBDT forecasts + dynamic broad-universe Barra**) across **116 realized months** (Jan 2015 – Aug 2024), **50 fixed A-shares**, **10% single-name cap**, **next-session close fills**, **10 bp/side** cash-funded costs, and frozen suspended holdings:

| Strategy | Net CAGR | Ann. Volatility | Sharpe Ratio | ΔSharpe vs. 1/N [95% CI] | Max Drawdown | Monthly ES 95% | Ann. Turnover |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Mean–Variance Optimization** | **15.56%** | 34.38% | **0.528** | `+0.250 [0.046, 0.472]` | -46.58% | 18.37% | 9.06× |
| **Tree Top-25 (Equal Weight)** | **13.20%** | 33.73% | **0.469** | `+0.192 [0.080, 0.310]` | -49.10% | 17.32% | 6.20× |
| **Black–Litterman** | 7.58% | 31.32% | 0.321 | `+0.043 [-0.161, 0.272]` | -49.99% | 17.75% | 5.85× |
| **Risk Parity** | 6.23% | 32.12% | 0.281 | `+0.004 [-0.023, 0.030]` | -56.14% | 18.41% | 1.17× |
| **Eligible 1/N (Benchmark)** | 6.08% | 32.55% | 0.278 | Benchmark | -55.74% | 18.73% | 1.16× |
| **Global Minimum Variance** | 3.28% | 30.25% | 0.188 | `-0.090 [-0.335, 0.182]` | -59.58% | 17.26% | 4.17× |
| **Maximum Diversification** | -4.50% | 35.34% | -0.014 | `-0.292 [-0.522, -0.098]` | -73.71% | 20.96% | 5.02× |

MVO's Sharpe gain over Tree Top-25 (`+0.058`, 95% CI `[-0.125, 0.240]`) is statistically unresolved, while adding an L1 turnover penalty (`c = 0.001`) lowers MVO annual turnover from `9.06×` to `7.44×` with net Sharpe `0.532`.

<p align="center">
  <img src="docs/previews/tree_wealth_drawdown.png" alt="Out-of-sample cumulative net wealth and drawdown" width="84%" />
</p>

<details>
<summary><strong>Earlier Fama–MacBeth <code>final-reviewed</code> baseline table</strong> (click to expand)</summary>

| Strategy | Net Ann. Return | Ann. Volatility | Sharpe Ratio | Calmar Ratio | Max Drawdown | Monthly ES 95% | Ann. Turnover |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Mean–Variance Optimization** | 11.0% | 36.0% | 0.406 | 0.211 | -52.1% | 19.7% | 7.90× |
| **1/N (Eligible Benchmark)** | 7.9% | 34.4% | 0.331 | 0.155 | -51.0% | 20.2% | 1.08× |
| **Risk Parity** | 7.5% | 34.2% | 0.322 | 0.149 | -50.7% | 20.2% | 0.97× |
| **Black–Litterman** | 7.7% | 33.9% | 0.325 | 0.161 | -47.6% | 20.5% | 4.14× |
| **Global Minimum Variance** | 3.8% | 34.0% | 0.218 | 0.075 | -49.9% | 22.0% | 3.43× |
| **Maximum Diversification** | -2.8% | 37.3% | 0.049 | -0.038 | -73.5% | 21.5% | 2.45× |

</details>

## Core Financial Market Assumptions

| Part | Core Market Assumption | Modeling Decision | Empirical Evidence / Boundary |
| --- | --- | --- | --- |
| **Part 1 (Return)** | Cross-sectional A-share alpha reflects nonlinear interactions in ranked liquidity/volatility/return descriptors, noisy under multiple testing. | Broad cross-section rank scoring, Benjamini–Yekutieli (`q = 0.1`) screening, and 72-month rolling FM ridge (`λ = 0.1`) vs. gradient-boosted regression trees (GBDT). | Trees achieved higher screening Rank IC (`0.1419` vs. `0.1288`) and net CAGR (`12.36%` vs. `12.08%`). Fixed 2014 stock selection and vendor data vintages remain unverified. |
| **Part 2 (Risk)** | A-share co-movement is governed by persistent market/style factors plus weakly correlated idiosyncratic variance, with fat tails and volatility clustering. | Broad-universe Barra WLS factor model (up to 800 largest eligible A-shares from 2005-01, 8 styles) with eigenfactor adjustment and Student-*t* GARCH(1,1) factor & residual volatilities. | Broad Barra is positive definite at all 116 origins, wins `5/5` full-window QLIKE comparisons, and predicts `36.41%` vs. `34.55%` realized volatility on matched `1/N` targets. |
| **Part 3 (Portfolio)** | Long-only mean–variance utility with single-name caps trades expected alpha against covariance error and rebalance frictions. | Five long-only allocators (`w_i <= 10%`, `λ = 5.0`, BL with uniform/market-cap priors) restricted to month-end tradable stocks; L1 turnover penalty (`c = 0.001`) tested for MVO. | Net Sharpe was `0.528` for MVO, `0.469` for Tree Top-25, and `0.278` for Eligible `1/N`. Common factors explain `90%–94%` of variance for non-MaxDiv strategies. |
| **Part 4 (Evaluation & Execution)** | Month-end signals cannot fill retroactively at month-end close; A-share suspensions, limit-downs, blacklists, and fees govern net fat-tailed outcomes. | Targets frozen at month-end close and filled at next month's first trading close; 10 bp/side cash-funded fees, frozen unquoted/untradable holdings, zero-yield cash, Monthly ES 95%, and 6-month block-bootstrap CIs. | Frozen holdings occurred in `53–65` of `116` months, peaking at `44.6%–58.1%` NAV on 2020-02-03. Publication timestamps and nonlinear market impact are unavailable. |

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
| `tests/` | Unit & AST architecture tests (122 tests total with `part2_risk_model/tests`) | Shared |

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
  --tag final-reviewed-replay --mvo-turnover-penalty 0.001
```

[docs/final_tables.typ](docs/final_tables.typ) defaults to `tag="final-reviewed"`. Compile the report and refresh its preview with [Typst](https://typst.app/) (pass `--input tag=final-reviewed-replay` to bind a custom replay tag):

```bash
# Compile report
typst compile --root . docs/final_report.typ docs/deliverables/Final_Report.pdf

# Refresh PNG previews
typst compile --root . --format png --ppi 120 --pages 1 docs/final_report.typ docs/previews/report_p1.png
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
uv run sta4020-check-artifacts --covariance artifacts/part2/run1.csv \
  --weights artifacts/part3/run1/Portfolio_Weights.csv
uv run --extra final sta4020-evaluate --tag run1 --cost-bps 10 --next-month-close \
  --weights artifacts/part3/run1/Portfolio_Weights.csv
```

Pass `--descriptors /path/to/descriptors.pkl` to reuse an unpacked copy of `data/addition/descriptors.zip` (compact subset cache is enabled automatically). Pass `--tradability-data data` to both Part 3 and Part 4 for custom forecast files.

Broad Barra forecasts use data through the last forecast origin. Add `--include-next-realization` when exporting the realized factor returns for offline attribution. The final pipeline sets this option automatically.

</details>

## Working Agreement

- **Branches & PRs:** One branch per part (`part1/`–`part4/`) merging into `main`; run `pytest`, `sta4020-check-data`, and `sta4020-check-artifacts` before review.
- **Reproducibility:** Keep `data/` and `_incoming/` untracked; write every evaluation run to a fresh tag; quote numbers solely from `part4_evaluation/reports/`.
- **Bilingual Docs:** Keep `*.md` and `*.zh-CN.md` in sync when changing commands, paths, or contracts. Leave upstream `part2_risk_model/` docs untouched.

## TODO & Known Issues

**Completed:** Separated month-end decisions from next-session close fills ([order timing](docs/FINAL_EXPERIMENT_DESIGN.md#4-order-timing--delayed-execution-next_month_close)), required valid fill quotes across all strategies and 1/N ([execution_calendar.py](src/sta4020_project/shared/execution_calendar.py) · [tests](tests/test_delayed_execution.py)), and guarded completed `manifest.json` report directories against overwrites ([report.py](src/sta4020_project/part4/report.py) · [tests](tests/test_report.py)).

Remaining engineering and design items:

- [ ] **P2 · Move strict 1-to-1 next-month check into shared contracts** ([contracts.py](src/sta4020_project/shared/contracts.py), [Part3.py](part3_portfolio/Part3.py), [final.py](src/sta4020_project/pipeline/final.py)): catch missing intermediate return months in `audit` before Part 4 fails late.
- [ ] **P2 · Wire `FinalExperimentConfig` downstream**: connect `part1`, `part2`, and `cost_sweep` fields directly to pipeline execution.
- [ ] **P2 · Extend 6-cutoff look-ahead replay upstream** ([features.py](src/sta4020_project/part1/features.py), [broad_risk.py](src/sta4020_project/part2/broad_risk.py), [Part3.py](part3_portfolio/Part3.py)): extend Part 4's future-return perturbation test to feature, covariance, and weight generation.
- [ ] **Design · Verify announcement times and historical data vintages.** The retrospective chronological holdout isolates the selection window. A genuinely untouched evaluation and point-in-time vendor vintages remain open.
