<div align="center">

# STA4020 Final Project

**Forecasting and Allocating Across 50 China A-Shares (Jan 2015 – Aug 2024)**

English | [简体中文](README.zh-CN.md)

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-17465a?logo=python&logoColor=white)](pyproject.toml)
[![uv](https://img.shields.io/badge/env-uv-6e40c9)](https://docs.astral.sh/uv/)
[![Typst](https://img.shields.io/badge/docs-Typst-239dad)](docs/final_report.typ)
[![OOS Window](https://img.shields.io/badge/OOS-116%20months%20%7C%2050%20stocks-2e7d32)](#key-results)
[![Tests](https://img.shields.io/badge/tests-99%20passed-2e7d32)](tests/)

[Deliverables & Previews](#deliverables--previews) · [Key Results](#key-results) · [Architecture](#architecture) · [Quick Start](#quick-start) · [Reproduce Final](#reproduce-final-experiment) · [TODO](#todo--known-issues)

</div>

---

End-to-end monthly quantitative equity pipeline built for **CUHK-Shenzhen STA4020**: return forecasting (**Part 1**), Barra-style risk modeling (**Part 2**), constrained portfolio construction (**Part 3**), and out-of-sample evaluation with statistical inference and attribution (**Part 4**).

## Deliverables & Previews

Click either thumbnail or link below to view the compiled PDFs directly in GitHub's PDF viewer:

| Deliverable | Direct Preview (PDF) | Source (Typst) | Notes |
| --- | --- | --- | --- |
| **Final Report** | [Final_Report.pdf](docs/deliverables/Final_Report.pdf) | [final_report.typ](docs/final_report.typ) | 5 chapters, tables & figures bound to `manifest.json` |
| **Presentation Slides** | [Final_Slides.pdf](docs/deliverables/Final_Slides.pdf) | [final_slides.typ](docs/final_slides.typ) | 10-slide 16:9 deck covering Parts 1–4 |
| **Experiment Design** | [FINAL_EXPERIMENT_DESIGN.md](docs/FINAL_EXPERIMENT_DESIGN.md) | — | Pre-registered selection, risk & execution rules |
| **Engineering Plan** | [PLAN.md](docs/PLAN.md) | — | Deadlines, CSV contracts, work breakdown & risks |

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
        <img src="docs/previews/slides_p8.png" alt="Final Slides Results Preview" width="96%" />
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

Monthly out-of-sample evaluation across **116 realized months** (Jan 2015 – Aug 2024), **50 fixed A-shares**, **10% single-name cap**, **10 bp/side** cash-funded costs, and frozen suspended holdings:

| Strategy | Net Ann. Return | Ann. Volatility | Sharpe Ratio | Max Drawdown | Ann. Turnover |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Mean–Variance Optimization** | **11.1%** | 36.4% | **0.408** | -49.3% | 7.91x |
| **Black–Litterman** | 7.3% | **34.1%** | 0.315 | **-47.2%** | 4.13x |
| **1/N (Eligible Benchmark)** | 7.3% | 34.4% | 0.315 | -50.5% | 1.01x |
| **Risk Parity** | 7.0% | 34.3% | 0.307 | -50.3% | **0.89x** |
| **Global Minimum Variance** | 4.2% | 34.4% | 0.230 | -49.7% | 3.41x |
| **Maximum Diversification** | -2.4% | 37.0% | 0.059 | -71.9% | 2.41x |

<p align="center">
  <img src="docs/previews/wealth.png" alt="Out-of-sample cumulative net wealth" width="82%" />
</p>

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
| `docs/` | Guidelines, plan, Typst sources, compiled PDFs (`deliverables/`) & PNGs (`previews/`) | Shared |
| `tests/` | Unit & AST architecture tests (99 tests total with `part2_risk_model/tests`) | Shared |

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

Runs all 4 covariance estimators, return model selection, sensitivities, risk/style attribution, and contract audits into a fresh tag:

```bash
OPENBLAS_NUM_THREADS=1 uv run --locked --extra risk --extra final sta4020-run-final --tag final-recheck
```

To compare the baseline MVO with a buy/sell turnover penalty of `0.001`, run
the final pipeline with a fresh tag. Each MVO starts in cash and uses its own
month-end holdings as the decision reference. Both pay the same actual
execution cost of 10 bp per side.

```bash
OPENBLAS_NUM_THREADS=1 uv run --locked --extra risk --extra final sta4020-run-final \
  --tag final-mvo-turnover --mvo-turnover-penalty 0.001
```

The comparison, execution ledger, and target/reference holdings are under
`part4_evaluation/reports/final-mvo-turnover/experiments/mvo-turnover/`.
Across the 116 realized months from January 2015 through August 2024, the
penalty reduced annualized realized stock turnover from 789.16% to 615.81%.
Net annualized return moved from 10.67% to 10.69% and Sharpe from 0.398 to
0.401. This is a sensitivity on the main evaluation window.

Compile PDFs and refresh README previews with [Typst](https://typst.app/):

```bash
# Compile report and slides (add `--input tag=final-recheck` for a custom tag)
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

Implementation status and open backtest audit items.

- [x] **Separate month-end decisions from fills.** The final pipeline uses completed month-end inputs, then rebalances at the next month's first trading close. Monthly returns account for holdings on both sides of the fill. Targets are frozen and orders are assumed submitted before the first session's closing-auction cutoff. Vendor release times are unavailable. See [order timing](docs/FINAL_EXPERIMENT_DESIGN.md#order-timing).
- [x] **Require valid fill quotes.** The strategies and 1/N share the same fill rules. Missing quotes carry forward for valuation and leave blocked orders in existing holdings or cash. See the [calendar loader](src/sta4020_project/shared/execution_calendar.py) and [regression tests](tests/test_delayed_execution.py).
- [x] **P1 · Protect completed report directories**. The shared evaluation entry point and report writer reject writes to output directories that contain `manifest.json`. [Report guard](src/sta4020_project/part4/report.py) · [Regression tests](tests/test_report.py)
- [ ] **P2 · Anchor max drawdown to initial wealth (`1.0`)** ([metrics.py](src/sta4020_project/part4/metrics.py), [Part3.py](part3_portfolio/Part3.py)): `[-20%, +10%]` currently reports `0%` instead of `-20%`. Full-sample net drawdown across all six paths is unchanged, while MVO's 2021 subperiod drawdown corrects from `-5.15%` to `-9.50%`.
- [ ] **P2 · Enforce 1-to-1 next-month alignment in shared contracts** ([contracts.py](src/sta4020_project/shared/contracts.py), [Part3.py](part3_portfolio/Part3.py), [final.py](src/sta4020_project/pipeline/final.py)): `target_dates` maps both Jan and Feb origins to Mar if Feb returns are missing, passing `audit` until Part 4 fails late. Move the strict next-month check from `final.py` into `contracts.py`.
- [ ] **P2 · Wire `FinalExperimentConfig` into execution.** The `part1`, `part2`, `bl_tau`, and `cost_sweep` fields still need downstream wiring.
- [ ] **P2 · Extend sliced look-ahead replay upstream** ([features.py](src/sta4020_project/part1/features.py), [broad_risk.py](src/sta4020_project/part2/broad_risk.py), [Part3.py](part3_portfolio/Part3.py)): extend the 6-cutoff future-return perturbation replay from Part 4 execution to upstream feature, covariance, and weight generation.
- [ ] **Design · Separate model selection from post-selection evaluation & audit restatements** ([final.py](src/sta4020_project/pipeline/final.py), [final_report.typ](docs/final_report.typ)): the same 116-month window selects between FM and the accounting extension and reports the selected model's metrics, and a 1-month lag does not rule out vendor restatement back-filling ([CFA Institute model validation](https://rpc.cfainstitute.org/-/media/documents/article/rf-brief/investment-model-validation.pdf)). Frame current results as model-comparison evidence or reserve a post-selection holdout.
