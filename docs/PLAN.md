# Engineering Plan

English | [简体中文](PLAN.zh-CN.md)

**Status:** Final canonical pipeline (`final-tail-evaluation`) is complete on 50 fixed A-shares across 116 monthly out-of-sample returns (`2015-01-31` to `2024-08-31`), with compiled report/slide deliverables and full artifact verification.

Key reference documents:
- Financial market assumptions across Parts 1–4: [MARKET_ASSUMPTIONS.md](MARKET_ASSUMPTIONS.md)
- Pre-registered experimental protocol: [FINAL_EXPERIMENT_DESIGN.md](FINAL_EXPERIMENT_DESIGN.md)
- Course guidelines: [Project Guideline](STA4020_Final_Project_Guideline_Fall2026.pdf) · [Presentation Guideline](STA4020_Final_Presentation_Guideline_Fall2026.pdf) · [Report Guideline](STA4020_Final_Report_Guideline_Fall2026.pdf)

## 1. Deadlines & Rubric Alignment

| Milestone | Date | Weight | Requirements & Guidelines |
| --- | --- | --- | --- |
| Interim discussion | Nov 23 – Nov 27 | 20% | Baseline per part, end-to-end run, final model plan (complete). |
| Presentation slides | Dec 13, 23:59:59 | 40% | 10-minute presentation incl. Q&A; methodology, OOS results vs. `1/N` (Annualized Return, Volatility, Sharpe, Calmar, MaxDD), critical analysis. See [Presentation Guideline](STA4020_Final_Presentation_Guideline_Fall2026.pdf). |
| Final report + code + data | Dec 18, 23:59:59 | 40% | 2,500–3,000 word written report across 6 required sections (Intro 10%, Return 20%, Risk 20%, Portfolio 20%, Evaluation 20%, Conclusion 10%), reproducible code, supplementary data. See [Report Guideline](STA4020_Final_Report_Guideline_Fall2026.pdf). |

All reported numbers are generated through the single locked final pipeline (`sta4020-run-final`) recorded in [`part4_evaluation/reports/final-tail-evaluation/manifest.json`](../part4_evaluation/reports/final-tail-evaluation/manifest.json).

## 2. Current Status

### Data (complete)

| File | Content | Shape / range |
| --- | --- | --- |
| `data/monthly_returns.pkl` | Monthly simple total returns, wide | 355 × 5378, `1995-02` .. `2024-08` |
| `data/price.h5` | Daily adjusted prices and trading calendar | 324 MB, requires `h5py` |
| `data/mcap.pkl` | Month-end market cap, wide | 356 × 5634 |
| `data/daily_amount.pkl` | Daily traded value | 186 MB |
| `data/BLACKLIST.pkl`, `data/UNTRADABLE.pkl` | Daily exclusion flags | daily |
| `data/FF5.csv` | Fama–French five factors | 357 rows through `2024-09` |
| `data/risk_free.csv` | Daily risk-free rate | 7,223 rows |
| `data/zz500.pk` | CSI 500 daily bars | 4346 × 7 |
| `data/addition/descriptors.zip` | 213 monthly descriptors; see [assessment](ADDITION_DATA_ASSESSMENT.md) | 6,128 assets, `1999-12` .. `2026-08`, 2.59 GiB unpacked |

Industry classification is absent across all datasets (see risk R2 and [MARKET_ASSUMPTIONS.md](MARKET_ASSUMPTIONS.md) §2.3).

### Part 1 — Expected Return Model (complete)

- Fixed 50-asset universe locked on `2014-12-30` (`artifacts/part1/P1_Candidate_Universe.csv`); 116 origins (`2014-12-31` .. `2024-07-31`) mapped to 116 realized months (`2015-01-31` .. `2024-08-31`).
- Headless build (`sta4020-build-returns`) reproduces the 11-candidate Fama–MacBeth ridge forecast (`Rank IC +0.1270`, `ICIR 0.645`), the trailing 72-month historical mean (`Rank IC -0.0650`), and the pre-registered 6-descriptor lagged accounting extension (`Rank IC +0.1294`).
- The pre-registered promotion gate rejected the accounting extension (`IC gain +0.0024`, 95% CI `[-0.0005, +0.0054]`, MVO Sharpe `0.398 -> 0.391`; see [`model_selection.json`](../part4_evaluation/reports/final-tail-evaluation/model_selection.json)), selecting the 11-candidate FM forecast (`artifacts/part1/final-tail-evaluation/fm.csv`).
- See [Part 1 guide](../part1_return_model/README.md); `uv run sta4020-check-artifacts` confirms 0 contract errors.

### Part 2 — Covariance / Risk Model (complete)

- All four estimators—Broad Factor Model B (primary), Narrow Factor Model A, Expanding Sample, and Ledoit–Wolf—run across the identical 116 origins (`sta4020-build-risk`).
- Model B estimates Market + 8 styles on the top 800 liquid A-shares from `2005-02` (119 initial realized factor months) via $\sqrt{\text{mcap}}$-weighted constrained WLS with a single market industry intercept, and is strictly positive definite at `116/116` origins (vs. `89/116` for Sample).
- From the May 2023 close, active estimation omits delisted `300330.SZ`, freezing its pre-delisting specific variance and zeroing cross-covariances.
- Calibration diagnostics (predicted vs. realized gross vol, QLIKE, HAC Mincer–Zarnowitz, bias test, Ljung–Box $Q(6)$) are recorded in [`risk_calibration.csv`](../part4_evaluation/reports/final-tail-evaluation/tables/risk_calibration.csv).

### Part 3 — Portfolio Construction (complete)

- All five strategies (MVO, Black–Litterman, GMV, Maximum Diversification, Risk Parity) run across all 116 origins under a 10% single-name target cap, long-only full investment, and month-end vendor tradability/blacklist masks (`300330.SZ` zero weight from May 2023).
- Canonical weights live under `artifacts/part3/final-tail-evaluation/`, alongside full sensitivity grids over risk aversion ($\lambda \in \{2, 5, 10\}$), Black–Litterman priors (uniform vs. market cap), covariance methods (B, A, Sample, Ledoit–Wolf), return forecasts (FM, Extended, Historical), and L1 turnover-penalized MVO ($c = 0.001$).

### Part 4 — Evaluation & Deliverables (complete)

- Canonical evaluation lives in [`part4_evaluation/reports/final-tail-evaluation/REPORT.md`](../part4_evaluation/reports/final-tail-evaluation/REPORT.md) under causal `next_month_close` delayed execution with 10 bp/side cash-funded fees (Brent solver) and `0 / 10 / 30 / 50 bp` cost sweep.
- Reports all five guideline-required headline metrics (**Annualized Return, Annualized Volatility, Sharpe Ratio, Calmar Ratio, Maximum Drawdown**) alongside **Historical 95% Expected Shortfall (ES)**, **Worst Monthly Loss**, **paired circular block-bootstrap 95% Sharpe-difference CIs** (`4,000` draws at 6m main + 3m/12m sensitivity), **Newey–West HAC alpha**, exact **Signal vs. Timing/Residual attribution**, subperiod tables, weight/execution diagnostics, and figures.
- Compiled PDFs (`Final_Report.pdf`, `Final_Slides.pdf`) are generated from `docs/final_report.typ` and `docs/final_slides.typ` using canonical CSV outputs directly.

## 3. Artifact Contract

Parts exchange long or wide CSVs with an explicit `Date` column in monthly decimal simple return units. Calendar month-end dates align to `Actual_Returns.csv`; an origin at month-end `t` maps to the first realized month-end strictly after `t`.

| File | Producer | Consumer | Schema |
| --- | --- | --- | --- |
| `artifacts/part1/final-tail-evaluation/fm.csv` (and `artifacts/part1/P1_Expected_Returns.csv`) | Part 1 | Part 3 | Wide: `Date` + asset columns (next-month expected simple return). |
| `artifacts/part1/Actual_Returns.csv` | Part 1 | Part 3, Part 4 | Wide, identical columns; `Date` = realization month-end. |
| `artifacts/part1/P1_Candidate_Universe.csv` | Part 1 | all | Master 50-asset roster. |
| `artifacts/part2/final-tail-evaluation/P2_Covariance.csv` | Part 2 | Part 3 | Long: `Date`, `Asset_1`, `Asset_2`, `Covariance`. Complete `N × N` symmetric PD block per origin, monthly units. |
| `artifacts/part3/final-tail-evaluation/Portfolio_Weights.csv` | Part 3 | Part 4 | Long: `Date`, `Model`, `Asset`, `Weight`. Long-only, sum to 1 per `(Date, Model)`, 10% cap. |
| `artifacts/part3/OOS_Portfolio_Returns.csv` | Part 3 | Part 4 | `Date`, `Model`, `Portfolio_Return` (reconciliation only; Part 4 recomputes via `next_month_close` daily backtest). |

Contract rules:

1. Universe = intersection of the three core files (minimum 20 assets; canonical = 50).
2. Asset codes match `P1_Candidate_Universe.csv` verbatim.
3. All return forecasts and covariances are one-month decimal units.
4. Missing months raise errors rather than filling zeros.
5. Add new files/tags for new semantics rather than altering existing file meanings.

Verify with `uv run sta4020-check-artifacts` before integration commits.

## 4. Module Ownership & Completed Scope

- **Part 1 — Return model:** Documented 3-rung forecast ladder (historical mean, 11-candidate FM ridge, 6-descriptor lagged accounting extension), pre-registered promotion gate, and pre-`2014-12-31` universe lock.
- **Part 2 — Risk model:** Broad 800-stock WLS factor model (Model B) vs. Model A, Sample, and Ledoit–Wolf; 8 MAD-clipped styles (see [assessment](ADDITION_DATA_ASSESSMENT.md) §4.1); `300330.SZ` delisting variance freeze; OOS volatility, QLIKE, MZ, and Ljung–Box $Q(6)$ calibration.
- **Part 3 — Portfolio construction:** `part3_portfolio/Part3.py` implementing all five allocators, 10% cap, vendor masks, risk aversion and BL prior sensitivities, and L1 turnover-penalized MVO ($c = 0.001$).
- **Part 4 — Evaluation:** Causal delayed execution (`next_month_close`), five required metrics including Calmar Ratio, fat-tail Historical 95% ES and Worst Monthly Loss, paired circular block-bootstrap Sharpe-diff CIs (3m/6m/12m), Newey–West HAC alpha, exact `gap = signal + timing` attribution, 0–50 bp cost sweep, subperiod breakdown, and weight/execution diagnostics.

**Dependency order:** `data -> Part 1 forecasts -> Part 2 covariance -> Part 3 weights -> Part 4 report -> Typst PDFs`

## 5. Risks & Mitigations

| # | Risk | Impact | Mitigation |
| --- | --- | --- | --- |
| R1 | Short early history in Model A; broader cap reference in Model B. | Regime/reference-dependent covariance bias. | Compare Model B, Model A, Sample, and Ledoit–Wolf on the identical calendar and `1/N` path. |
| R2 | Missing industry labels across all vendor files. | Industry block collapses to single market intercept. | Document explicitly in [MARKET_ASSUMPTIONS.md](MARKET_ASSUMPTIONS.md) §2.3 and final report limitations; rely on eight style factors. |
| R3 | 24-month mock fixture in tests. | Below 60-month course requirement. | Fixture for unit tests only; quote numbers solely from `part4_evaluation/reports/final-tail-evaluation/`. |
| R4 | Cross-part universe mismatch. | Misaligned weights. | `P1_Candidate_Universe.csv` is master; `checks.py` enforces exact intersection. |
| R5 | Look-ahead in selection, accounting lags, or execution timing. | Invalidates OOS conclusions. | Penultimate-close Part 1 signals, 1-month accounting lag, formation-month Part 2 selection, and `next_month_close` delayed execution audited in tests. |
| R6 | Untradable/suspended stocks in target weights. | Unrealistic fills and overstated returns. | Apply `BLACKLIST`/`UNTRADABLE` masks in Part 3; freeze blocked positions and track idle cash in Part 4. |
| R7 | Optimistic cost assumptions. | Overstated net performance of high-turnover strategies. | Report `0 / 10 / 30 / 50 bp` sweep and L1 turnover-penalized MVO (`c = 0.001`). |
| R8 | Gaussian inference under fat tails & volatility clustering. | Understated uncertainty on Sharpe comparisons. | Replace Gaussian Memmel as primary test with Historical 95% ES and 4,000-draw paired circular block-bootstrap Sharpe-diff CIs (3m/6m/12m). |
| R9 | Reproducibility & deliverable verification. | Code and report grading risk. | Locked `uv.lock`, SHA-256 `manifest.json`, unit test suite, and single-command `sta4020-run-final`. |
| R10 | `300330.SZ` delisting (zero returns from `2023-06`). | Minimum-variance optimizers treat zero return as zero risk. | Zero target weight from `2023-05` in Part 3 and `1/N`; freeze pre-delisting specific variance in Part 2; marked cash settlement in Part 4. |
| R11 | Undocumented vendor release timestamps / restatements. | Potential backfill or cutoff latency. | Disclose explicitly in [FINAL_EXPERIMENT_DESIGN.md](FINAL_EXPERIMENT_DESIGN.md) and [MARKET_ASSUMPTIONS.md](MARKET_ASSUMPTIONS.md). |

## 6. Integration & Reproduction Workflow

- Feature branches `part1/`, `part2/`, `part3/`, `part4/` merge via PR into `main`.
- Attach `uv run sta4020-check-artifacts` and `uv run pytest` output to PRs touching `artifacts/` or pipeline code.
- Freeze each canonical run under `part4_evaluation/reports/<tag>/` with recorded `manifest.json` and `model_selection.json`.
- Reproduce the full canonical pipeline from the repository root using `uv`:

~~~bash
uv run sta4020-check-data
uv run --locked --extra risk --extra final sta4020-run-final --tag final-tail-evaluation-replay --mvo-turnover-penalty 0.001
~~~

## 7. Decision Log

| Date | Decision | Rationale |
| --- | --- | --- |
| 2026-11-21 | Separate `group-project` git repository; vendor `part2_risk_model/` directly. | Isolates group deliverables and ensures graded zip archives preserve all code (`PROVENANCE.md`). |
| 2026-11-21 | Default to revised 11-candidate FM forecast and locked 50-stock pool. | Supersedes legacy validation panel and prevents survivorship pruning. |
| 2026-11-21 | Parameterize one-way costs across `0, 10, 30, 50 bp`; quote metrics solely from Part 4 reports. | `10 bp` is the base case; sweep exposes where MVO falls below `1/N` (`50 bp`). |
| 2026-11-22 | Adopt Model B (top 800 liquid A-shares from `2005-02`) as primary final covariance. | Extends initial factor history from 23 to 119 months while keeping 116/116 PD blocks. |
| 2026-11-22 | Pre-register 6 lagged accounting descriptors with 3-part promotion gate. | Controls look-ahead and multiple-testing overfitting; gate rejected extension and retained FM. |
| 2026-11-29 | Adopt `next_month_close` delayed execution and L1 turnover-penalized MVO sensitivity (`c = 0.001`). | Eliminates same-close execution look-ahead and demonstrates practical turnover reduction (`7.89x -> 6.16x`). |
| 2026-11-29 | Promote fat-tail ES 95%, Worst Monthly Loss, Calmar Ratio, and paired circular block-bootstrap Sharpe-diff CIs (3m/6m/12m) as canonical Part 4 evaluation (`final-tail-evaluation`). | Matches Final Report/Presentation guidelines and addresses non-normal, serially dependent A-share returns. |

## 8. Definition of Done

- All core artifacts pass `sta4020-check-artifacts` (50 assets, 116 OOS months ≥ 60-month requirement) and `pytest`.
- Canonical summary table compares all five strategies against eligible `1/N` on all five required metrics (**Annualized Return, Annualized Volatility, Sharpe Ratio, Calmar Ratio, Maximum Drawdown**) plus fat-tail **Historical 95% ES** and **Worst Monthly Loss**.
- Dependence-robust statistical tests (**paired circular block-bootstrap 95% Sharpe-difference CIs at 3m/6m/12m** and **Newey–West HAC alpha**) distinguish statistical significance from economic magnitude.
- Cost sensitivity (`0–50 bp`), turnover penalty (`c = 0.001`), risk calibration, and subperiod tables are included and cross-referenced.
- Part 1–4 financial market assumptions are explicitly documented in [MARKET_ASSUMPTIONS.md](MARKET_ASSUMPTIONS.md) and linked to empirical outcomes.
- Final report (2,500–3,000 words) and 10-minute presentation slides comply with [Report Guideline](STA4020_Final_Report_Guideline_Fall2026.pdf) and [Presentation Guideline](STA4020_Final_Presentation_Guideline_Fall2026.pdf), with clean checkout + `data/` reproducing every reported figure.
