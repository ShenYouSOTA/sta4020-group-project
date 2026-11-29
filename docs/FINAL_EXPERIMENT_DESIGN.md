# Final Experiment Design

This document freezes the pre-registered experimental protocol executed by `sta4020-run-final` for the canonical run in [`part4_evaluation/reports/final-tail-evaluation/`](../part4_evaluation/reports/final-tail-evaluation/REPORT.md). For the underlying financial market hypotheses motivating each choice across Parts 1–4, see [MARKET_ASSUMPTIONS.md](MARKET_ASSUMPTIONS.md). For project milestones and deliverables, see [PLAN.md](PLAN.md).

## 1. Part 1 — Return Model & Pre-Registered Accounting Extension

Freeze the Part 1 extension before fitting. Add six accounting candidates to the existing eleven:

- Book-to-market (`book_value_to_total_mktcap_mrq`)
- Earnings yield (`net_profit_to_total_mktcap_ttm`)
- Return on invested capital (`return_on_invested_capital_ttm`)
- Gross profitability (`gross_profit_to_asset_ttm`)
- Accruals (`accrual_to_asset_ttm`)
- Leverage (`total_liab_to_total_asset_mrq`)

All six enter with a one-calendar-month lag and use the existing broad eligible cross-section, mid-rank scoring, coverage filters, Benjamini–Yekutieli FDR selection ($q \le 0.10$), and 72-month Fama–MacBeth ridge ($\lambda = 0.10$). Compare against the eleven-candidate FM baseline and a trailing 72-month asset mean ending in the month before the origin, keeping the original 50-stock pool locked on `2014-12-30` for all runs.

### Promotion Gate & Conditional Coverage Sensitivity

Promote the accounting extension only if all three conditions hold simultaneously:

1. Its paired monthly Rank IC gain has a strictly positive six-month circular block-bootstrap 95% interval.
2. Its mean IC gain is positive in months at or above median broad descriptor coverage (including ties).
3. Its net mean–variance Sharpe ratio at 10 bp is at least the existing FM Sharpe (break ties in favor of the original FM).

Also report conditional portfolio metrics in realization years whose mean eligible-universe coverage is at or above the annual median. Keep the original training and execution paths intact so the year restriction changes only the reported evaluation months.

## 2. Part 2 — Broad-Universe Risk Model & Calibration

For Part 2 Model B, select up to the 800 largest positive-cap names with observed formation-month styles after composite aggregation. Select strictly by formation-month data, then use observable next-month excess returns for the realized $\sqrt{\text{mcap}}$-weighted constrained WLS fit. Apply the broad sample's normalization coordinates to map the 50-stock fixed pool before next-month returns are observed.

Forecast covariance via $\Sigma_t = X_t F_t X_t^\top + \mathrm{diag}(s_t^2)$ with expanding sample factor covariance $F_t$ and expanding fixed-pool specific residual variances $s_t^2$. Compare all four covariance methods (Model B, Model A, Sample, Ledoit–Wolf) under identical portfolio settings: risk aversion $\lambda = 5$, 10% single-name target cap, and a uniform Black–Litterman prior (converting total views to excess returns via the most recent observed monthly risk-free return).

Use the common executed `1/N` path to assess variance forecasts across all four methods alongside realized strategy volatility. The primary final runs use Model B. Report annualized volatility of gross realized returns alongside predicted volatility, QLIKE loss, Mincer–Zarnowitz regression with HAC errors, HAC normalized calibration-error bias test, and six-lag Ljung–Box $Q(6)$ diagnostics.

## 3. Part 3 — Portfolio Construction Sensitivities

Evaluate all five strategies (Mean–Variance Optimization, Black–Litterman, Global Minimum Variance, Maximum Diversification, and Risk Parity) under shared long-only ($w_i \ge 0$), fully invested ($\sum w_i = 1$), 10% target cap ($w_i \le 0.10$), and month-end vendor eligibility masks (`BLACKLIST.pkl`, `UNTRADABLE.pkl`, and zero target weight for `300330.SZ` from May 2023). Portfolio sensitivities vary:

- Risk aversion $\lambda \in \{2, 5, 10\}$
- Black–Litterman prior: uniform (`1/N`) vs. eligible market capitalization
- One-way transaction costs: `0`, `10`, `30`, and `50` bp

## 4. Order Timing & Delayed Execution (`next_month_close`)

1. **Decision.** After the last trading close of month `t`, Part 3 computes targets using the completed month's risk and market inputs once available. Part 1 signals retain their original forecast labels.
2. **Submission.** Freeze targets and submit orders before the applicable closing-auction order cutoff on the first trading day of month `t+1`. All decision inputs must be available before submission; if an input misses the cutoff, keep the prior holdings at that close.
3. **Execution.** The five portfolios and eligible `1/N` benchmark simulate fills at that day's close. Execution-day quotes and trading flags confirm fills and may leave orders unfilled; they do not enter target construction.

The daily backtest models exact decision and execution dates (`2014-12-31` first decision -> `2015-01-05` first simulated fill) and assumes timely publication of month-end inputs before the closing-auction cutoff. The dataset contains no intraday order or vendor release timestamps to verify submission cutoffs or defer late inputs automatically.

At the execution close:

- An unavailable close or `UNTRADABLE.pkl` flag freezes the existing position; a new `BLACKLIST.pkl` flag blocks purchases.
- Missing closes are carried at the last valid adjusted close for valuation only.
- Unfilled purchases remain in idle cash earning `0%`.
- The cash budget charges `10 bp` per side on market buy and sell notionals (solved nonlinearly via Brent's method).
- Pre-trade holdings earn returns through the execution close, and post-trade holdings earn the remainder of the calendar month. The 10% cap applies to optimized target weights; frozen holdings may drift above 10%.
- At the May 2023 decision, `300330.SZ` follows the vendor delisting mark proxy, with any remaining exposure booked as a separate cash settlement at the scheduled June rebalance outside market turnover.

## 5. MVO Turnover Penalty Sensitivity

Compare unpenalized MVO (`c = 0`) against L1 turnover-penalized MVO (`c = 0.001`) on the same realized months, selected FM forecast, Model B covariance, risk aversion ($\lambda = 5$), 10% target cap, and decision eligibility. Add $c \sum_i |w_i - w_{i,\text{ref}}|$ to the MVO loss:

- Each strategy starts entirely in cash.
- At subsequent decisions, the reference $w_{i,\text{ref}}$ is the strategy's own actual holdings (including frozen names and cash from unfilled orders) marked through the decision month's final close, with cash included in NAV.
- The L1 sum runs over stocks, capturing purchases financed from cash; next-month quotes and flags enter strictly after targets are fixed.

Both paths incur `10 bp` per side on actual fills. Report planned turnover, annualized realized turnover, cumulative monthly fee fractions, net annualized return, volatility, Sharpe ratio, Calmar ratio, maximum drawdown, historical 95% ES, worst monthly loss, and paired block-bootstrap Sharpe comparisons. Treat this as a fixed-coefficient sensitivity on the main window, inheriting the same forecast-selection and input-availability boundaries.

## 6. Fat-Tail & Non-Normal Evaluation

Because A-share monthly returns exhibit skewness, heavy left tails, and volatility clustering, the canonical evaluation ([`part4_evaluation/reports/final-tail-evaluation/REPORT.md`](../part4_evaluation/reports/final-tail-evaluation/REPORT.md)) augments classical mean–variance metrics with non-normal tail and dependence-robust inference:

- **Core headline metrics:** Annualized Return, Annualized Volatility, Sharpe Ratio (using monthly compounded daily risk-free rates), Calmar Ratio, and Maximum Drawdown (on compounded net wealth), plus Sortino Ratio, Hit Rate, Annual Turnover, and Cumulative Cost.
- **Downside tail risk:** Historical 95% Expected Shortfall (ES) averaging signed losses over the worst 5% of net monthly returns with fractional cutoff weighting (5.8 months of probability mass at $T = 116$; Acerbi & Tasche, 2002), paired with Worst Monthly Loss.
- **Dependence-robust Sharpe inference:** Annualized net excess-return Sharpe differences vs. `1/N` (and `c = 0.001` vs. `c = 0` MVO) evaluated via `4,000` paired circular block-bootstrap draws (seed `0`), reporting 95% percentile intervals at **6 months** (main) alongside **3-month** and **12-month** sensitivity block lengths. Legacy asymptotic Memmel $z$-statistics and $p$-values are retained in CSV outputs for reference only.
- **Active return attribution & HAC tests:** Newey–West HAC Jensen's alpha against `1/N`, exact decomposition of gross active return into centered **Signal tilt** and **Timing / Execution residual**, and the `0 / 10 / 30 / 50 bp` one-way transaction-cost sweep.
