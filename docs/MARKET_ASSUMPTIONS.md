# Financial Market Assumptions Across Parts 1–4

English | [简体中文](MARKET_ASSUMPTIONS.zh-CN.md)

Every modeling decision in this project encodes a concrete belief about how China A-share returns, covariances, trading frictions, and tail risks behave. Making those financial market assumptions explicit clarifies **why** each part is designed the way it is, **how** design choices propagate from signal generation to realized wealth, and **where** each model's boundary lies.

All empirical figures below come from the canonical 50-stock, 116-month out-of-sample evaluation (`2015-01-31` to `2024-08-31`) in [part4_evaluation/reports/final-reviewed/REPORT.md](../part4_evaluation/reports/final-reviewed/REPORT.md) and its companion tables under [`tables/`](../part4_evaluation/reports/final-reviewed/tables/performance_summary.csv). For the chronological experimental protocol, see [FINAL_EXPERIMENT_DESIGN.md](FINAL_EXPERIMENT_DESIGN.md).

---

## Executive Overview Matrix

| Part | Financial Market Assumption | Key Modeling Decision | Code / Verification Anchor | Empirical Evidence & Known Boundary |
| --- | --- | --- | --- | --- |
| **Part 1**<br>Expected Return Model | Cross-sectional risk premia are time-varying and weak-form price/volume/volatility anomalies outperform stationary asset means; A-share returns are heavy-tailed and prone to multiple-testing bias; accounting data arrive with reporting lags. | 72-month rolling Fama–MacBeth cross-sectional ridge ($\lambda = 0.10$) on 11 candidates; mid-rank scaling $\sqrt{12}(u - 0.5)$ + 1%/99% target winsorization; 6-month circular block bootstrap + Benjamini–Yekutieli FDR ($q \le 0.10$); penultimate-close signals (`t-1` day); chronological 1-month-lagged accounting promotion gate; fixed 50-stock roster locked on `2014-12-30`. | [`forecasts.py`](../src/sta4020_project/part1/forecasts.py), [`features.py`](../src/sta4020_project/part1/features.py), [`model_selection.json`](../part4_evaluation/reports/final-reviewed/model_selection.json) | FM achieves mean Rank IC 0.127. The gate rejects the extension on the first 56 months, with evaluation on the subsequent 60. Vendor release times and restatement histories are unavailable. |
| **Part 2**<br>Covariance / Risk Model | Stock comovements follow a low-dimensional systematic factor structure; style premia are market-wide and heteroskedastic in market cap; descriptors contain extreme outliers; delisting is not zero risk. | Barra-style decomposition $\Sigma_t = X_t F_t X_t^\top + \mathrm{diag}(s_t^2)$; broad Model B fits Market + 8 styles on top 800 liquid A-shares from `2005-02` (119 initial months) via $\sqrt{\text{mcap}}$-weighted constrained WLS; monthly $5 \times 1.4826 \times \text{MAD}$ clipping and cap-weighted centering; freeze `300330.SZ` pre-delisting specific variance and zero cross-covariances from `2023-05`. | [`broad_risk.py`](../src/sta4020_project/part2/broad_risk.py), [`styles.py`](../src/sta4020_project/part2/styles.py), [`risk.py`](../src/sta4020_project/part2/risk.py), [`factor_model.py`](../part2_risk_model/src/risk_model/factor_model.py), [`test_risk.py`](../tests/test_risk.py) | Model B is positive definite at every origin. For fixed-target 1/N, predicted volatility is 42.3% and realized volatility is 35.6%. |
| **Part 3**<br>Portfolio Construction | Allocators encode distinct beliefs on whether expected returns are predictable and how standalone volatility relates to reward; A-share institutional mandates prohibit shorting and concentration while penalizing excessive turnover. | Five strategies under shared long-only ($w_i \ge 0$), fully invested ($\sum w_i = 1$), 10% single-name cap ($w_i \le 0.10$), and vendor tradability masks: MVO ($\lambda = 5$), Black–Litterman ($\Omega = 2\tau\,\mathrm{diag}(\Sigma)$, uniform vs cap prior), GMV, Max Diversification, Risk Parity; plus L1 turnover-penalized MVO ($c = 0.001$). | [`Part3.py`](../part3_portfolio/Part3.py), [`test_descriptors_and_part3.py`](../tests/test_descriptors_and_part3.py), [`portfolio_sensitivity.csv`](../part4_evaluation/reports/final-reviewed/tables/portfolio_sensitivity.csv) | Net Sharpe is 0.406 for MVO and 0.460 for top-25 FM equal weighting. The L1 penalty cuts annual traded notional from 7.90x to 6.16x. |
| **Part 4**<br>Execution, Fat-Tail Risk & Statistical Inference | Month-end signals cannot execute at the same close; suspensions, price limits, and cash-funded fees distort realized weights; A-share returns exhibit fat tails, skewness, and serial dependence that invalidate Gaussian tests. | Causal delayed execution (`next_month_close`) at first trading close of month `t+1` splitting pre-trade drift and post-trade holdings; freeze untradable/missing-quote holdings, block blacklisted buys, 0%-yield idle cash, Brent-solved 10 bp/side fees (0/10/30/50 bp sweep); Historical 95% ES, Worst Monthly Loss, 4,000-draw circular block-bootstrap Sharpe-diff CIs (3m/6m/12m), Newey–West HAC alpha, and pre- and post-fill ledger attribution. | [`backtest.py`](../src/sta4020_project/part4/backtest.py), [`metrics.py`](../src/sta4020_project/part4/metrics.py), [`stats.py`](../src/sta4020_project/part4/stats.py), [`attribution.py`](../src/sta4020_project/part4/attribution.py), [`test_delayed_execution.py`](../tests/test_delayed_execution.py), [`test_metrics.py`](../tests/test_metrics.py) | The MVO Sharpe-gap interval against 1/N is `[-0.123, +0.268]`. Vendor release times and closing-auction capacity remain unverified. |

---

## Part 1 — Expected Return Model Assumptions

### 1.1 Time-Varying Cross-Sectional Risk Premia vs. Stationary Asset Means

- **Market assumption:** Individual A-share expected returns are not stationary constants that can be estimated from each stock's own trailing sample average. Instead, expected returns vary across stocks and over time as a function of observable firm characteristics (size, liquidity, short- and medium-horizon momentum/reversal, volatility, and statistical PCA loadings).
- **Modeling decision:** Rather than projecting individual trailing 72-month means (`historical`), Part 1 runs a **72-month rolling Fama–MacBeth cross-sectional ridge regression** ($\lambda = 0.10$ on the slopes, unpenalized intercept) over 11 price-, volume-, volatility-, and PCA-based candidates across the broad eligible Shanghai and Shenzhen cross-section (`fama_macbeth_ridge` in [`forecasts.py`](../src/sta4020_project/part1/forecasts.py)).
- **Empirical evidence:** In [`return_forecasts.csv`](../part4_evaluation/reports/final-reviewed/tables/return_forecasts.csv) and [`forecast_portfolios.csv`](../part4_evaluation/reports/final-reviewed/tables/forecast_portfolios.csv):
  - **Fama–MacBeth (11 candidates)** has mean Rank IC 0.127, net MVO Sharpe 0.406, and net CAGR 10.99%.
  - **Trailing 72-month asset mean** has mean Rank IC −0.065, net MVO Sharpe 0.072, and net CAGR -1.53%.
  - The negative Rank IC of trailing asset means reflects long-horizon mean reversion in A-shares: past multi-year winners tend to underperform, so assuming stationary stock means actively destroys portfolio value.

### 1.2 Non-Normality, Extreme Outliers & Multiple-Testing Risk

- **Market assumption:** Cross-sectional A-share descriptors and monthly returns are heavily skewed and fat-tailed, and monthly factor ICs exhibit serial correlation. Evaluating many candidate predictors without robust scaling and multiple-testing control invites data-snooping false positives.
- **Modeling decision:**
  1. **Cross-sectional mid-rank normalization** (`rank_features` in [`forecasts.py`](../src/sta4020_project/part1/forecasts.py)): each feature is mapped to uniform mid-ranks $u \in (0, 1)$ and rescaled to $\sqrt{12}(u - 0.5)$ (mean $0$, variance $1$), neutralizing heavy tails and nonlinear monotonic scale distortions; missing values are imputed at the cross-sectional center ($0$).
  2. **Target winsorization:** monthly training returns are winsorized at the `1%` and `99%` percentiles (`training_statistics`) so limit-up/limit-down spikes do not dominate cross-sectional slopes.
  3. **Dependence-aware FDR screening** (`screen_factors`, `block_draws`, `by_adjust`): each candidate must have at least `100` valid stock pairs per month and `48` valid months within the 72-month window; Spearman Rank IC significance is tested via **6-month circular block resampling** (`1,999` draws, seed `4020`) and adjusted with **Benjamini–Yekutieli FDR** ($q \le 0.10$), which remains valid under arbitrary positive or negative correlation across candidates.

### 1.3 Information Arrival & Accounting Reporting Lag

- **Market assumption:** Market prices and turnover are observable at the trading close, whereas fundamental accounting statements arrive with reporting delays and cannot be used contemporaneously without look-ahead bias.
- **Modeling decision:**
  1. **Penultimate-close signal timing:** Part 1 forms signals at each month's **penultimate trading close** (`t-1` day, `signal_close` in [`features.py`](../src/sta4020_project/part1/features.py)) using only mature next-month labels through month `t-1` (e.g., a December signal trains on features through October paired with November realized returns).
  2. **Chronological 1-month accounting lag & promotion gate:** Six accounting descriptors—book-to-market, earnings yield, return on invested capital, gross profitability, accruals, and leverage—enter with a **1-calendar-month lag** and are evaluated under a chronological promotion rule ([FINAL_EXPERIMENT_DESIGN.md](FINAL_EXPERIMENT_DESIGN.md)) requiring all three conditions simultaneously: (i) positive 6-month paired block-bootstrap 95% CI for monthly Rank IC gain, (ii) positive IC gain in at-or-above-median coverage months, and (iii) net MVO Sharpe at 10 bp at least equal to the 11-candidate FM baseline.
- The 56-month development IC gain was 0.0036 (95% CI [−0.0004, +0.0078]), so the gate retained FM. The subsequent 60-month net MVO Sharpe was 0.330. Full-window comparisons are descriptive. The vendor lacks historical release timestamps and restatement records. [Model selection](../part4_evaluation/reports/final-reviewed/model_selection.json)

### 1.4 Fixed-Universe Experimental Control

- **Market assumption:** Evaluating return, risk, and allocation models across a changing investment universe confounds modeling choices with universe turnover and survivorship bias.
- **Modeling decision:** The 50-stock universe (`artifacts/part1/P1_Candidate_Universe.csv`) is locked once on `2014-12-30` using labels strictly through November 2014, and held fixed across all 116 out-of-sample months—including `300330.SZ`, which later delists in mid-2023.
- **Boundary:** Keeping the delisting stock avoids survivorship pruning, but a fixed 50-stock roster also reflects the size and liquidity cohort selected in late 2014 rather than a dynamically refreshed index.

---

## Part 2 — Covariance / Risk Model Assumptions

### 2.1 Low-Dimensional Systematic Factor Structure

- **Market assumption:** Individual equity returns share a small set of systematic market and style drivers plus mutually uncorrelated asset-specific noise. Estimating an unconstrained $N \times N$ sample covariance matrix from short monthly histories ($T \approx N = 50$) produces rank-deficient, ill-conditioned matrices that amplify optimizer error.
- **Modeling decision:** Part 2 decomposes monthly excess-return covariance as
  $$\Sigma_t = X_t F_t X_t^\top + \mathrm{diag}(s_t^2)$$
  where $X_t$ holds beginning-of-month exposures, $F_t$ is the expanding sample covariance of realized factor returns, and $s_t^2$ is the expanding diagonal vector of fixed-pool specific residual variances (`forecast_components` in [`broad_risk.py`](../src/sta4020_project/part2/broad_risk.py)).
- **Empirical evidence:** In [`covariance_diagnostics.csv`](../part4_evaluation/reports/final-reviewed/tables/covariance_diagnostics.csv), unconstrained `Sample` covariance is positive definite at only `89/116` origins (`27` rank-deficient early months, minimum eigenvalue `-1.68e-16`), whereas `Model B` (`116/116`, min eigenvalue `0.00316`), `Model A` (`116/116`, `0.00278`), and `Ledoit–Wolf` (`116/116`, `0.00331`) are strictly positive definite across the entire sample.

### 2.2 Broad-Market Factor Pricing & Heteroskedastic Cap Weighting

- **Market assumption:** Systematic style premia (Market plus 8 styles: Size, Value, Momentum, Short-Term Reversal, Residual Volatility, Liquidity, Quality, Leverage) are priced across the entire A-share market rather than solely inside a 50-stock subset, and idiosyncratic return variance declines with firm size ($\mathrm{Var}(\epsilon_i) \propto 1 / \sqrt{\text{mcap}_i}$).
- **Modeling decision:**
  - **Broad estimation universe (Model B):** Rather than estimating factor returns on the narrow 50-stock pool from `2013-01` (Model A, only `23` realized factor months at the `2014-12-31` origin), Model B selects up to the **800 largest positive-cap A-shares** with observed formation-month styles each month from `2005-02` onward (`119` initial realized factor months at `2014-12-31`; all `235` broad cross-sections attained the full `800` names) (`estimate_history` in [`broad_risk.py`](../src/sta4020_project/part2/broad_risk.py)). Fixed-pool exposures are mapped into the exact same broad normalization coordinates before next-month returns are observed.
  - **$\sqrt{\text{mcap}}$-weighted constrained WLS:** Cross-sectional factor regressions weight observations by $\sqrt{\text{mcap}_i}$ (`factor_model.py` in [`part2_risk_model`](../part2_risk_model/src/risk_model/factor_model.py)), implementing generalized least squares under inverse-square-root-cap heteroskedasticity so small-cap noise does not corrupt style return estimates.
- **Empirical evidence:** Across the `235` broad monthly fits, multicollinearity remained well controlled (maximum monthly VIF `3.36`, largest median absolute pairwise style correlation `0.36`, largest top-5 eigenvalue trace share `69.7%`). On MVO, Model B also lowered realized turnover relative to narrow-pool Model A (`7.90x` vs `10.23x` in [`risk_portfolios.csv`](../part4_evaluation/reports/final-reviewed/tables/risk_portfolios.csv)).

### 2.3 Robust Descriptor Scaling & Missing Industry Boundary

- **Market assumption:** Raw accounting and market descriptors contain extreme A-share outliers; ideally, cross-sectional factor models separate industry shocks from style shocks.
- **Modeling decision:** In [`styles.py`](../src/sta4020_project/part2/styles.py) (`transform_component`), each formation-month descriptor is log-transformed where appropriate (Size, Turnover), sign-aligned (short momentum and accruals reversed for Reversal and Quality), clipped at **$5 \times 1.4826 \times \text{MAD}$** around the cross-sectional median, centered by **market-cap weights**, and scaled by sample standard deviation within the broad group.
- **Known boundary:** Because none of the vendor datasets contain GICS/SW/CITIC industry classifications, the industry block collapses to a **single market intercept** constrained to zero alongside the explicit market factor. Sector-specific comovements are therefore absorbed into style exposures or residual variance rather than explicit industry factors.

### 2.4 Delisting Risk Continuity

- **Market assumption:** When a delisted stock (`300330.SZ`) records zero returns from June 2023 onward, a naive covariance estimator treats it as a zero-volatility risk-free asset, causing minimum-variance optimizers to pile into a dead security.
- **Modeling decision:** From the May 2023 origin onward, Part 2 excludes `300330.SZ` from active estimation, **freezes its standalone variance at its pre-delisting specific variance**, and sets all its cross-covariances to zero (`restore_delisted_asset` in [`risk.py`](../src/sta4020_project/part2/risk.py)), while Part 3 and the 1/N benchmark enforce zero target weight.

### 2.5 Unconditional Expanding Covariance vs. Volatility Clustering

- **Market assumption & empirical boundary:** Expanding-window sample covariances of factor returns and residuals assume long-run stability of second moments, prioritizing low estimation variance over rapid regime adaptation.
- **Empirical evidence:** In [`risk_decomposition.csv`](../part4_evaluation/reports/final-reviewed/tables/risk_decomposition.csv) and [`risk_calibration.csv`](../part4_evaluation/reports/final-reviewed/tables/risk_calibration.csv):
  - Model B captures cross-sectional risk structure cleanly (`93.8%` factor variance share for MVO, `97.7%` for 1/N).
  - Model B predicts annual volatility of 42.3% versus 35.6% realized for the fixed-target 1/N path. Its QLIKE is −3.509. Executed strategy risk is evaluated separately.
  - Ljung–Box tests yield $p < 0.001$ for all four covariance models, consistent with residual volatility clustering.

---

## Part 3 — Portfolio Construction Assumptions

### 3.1 Five Belief Regimes on Return Predictability & Diversification

All five allocators in [`Part3.py`](../part3_portfolio/Part3.py) solve monthly long-only optimization problems over the identical eligible universe and Model B covariance matrix (symmetrized with an eigenvalue floor of $10^{-10}$), representing five distinct financial hypotheses:

| Strategy | Underlying Market Belief | Mathematical Formulation | Canonical Result (`10 bp`, Model B) |
| --- | --- | --- | --- |
| **Mean–Variance Optimization (MVO)** | Expected return forecasts are reliable enough to trade off directly against portfolio variance (and turnover). | $\max_w\; w^\top \mu - \frac{\lambda}{2} w^\top \Sigma w$, $\lambda = 5$ (monthly units; sensitivity $\lambda \in \{2, 5, 10\}$) | Net CAGR 10.99%, Sharpe 0.406, maximum drawdown -52.1%, and annual traded notional 7.90x. |
| **Black–Litterman (BL)** | Raw return forecasts are noisy; optimal allocation should shrink active views toward an equilibrium prior $\Pi = \lambda \Sigma w_M$. | Posterior $\mu_{\text{BL}}$ blending $\Pi$ with FM excess views ($\Omega = 2\tau\,\mathrm{diag}(\Sigma)$; uniform prior main, market-cap prior sensitivity) | Net CAGR 7.67%, Sharpe 0.325, maximum drawdown -47.6%, and annual traded notional 4.14x. |
| **Global Minimum Variance (GMV)** | Expected return forecasts are too noisy to trust; minimizing total variance alone improves risk-adjusted performance. | $\min_w\; w^\top \Sigma w$ | Net CAGR 3.76%, Sharpe 0.218, maximum drawdown -49.9%, and annual traded notional 3.43x. |
| **Maximum Diversification (MaxDiv)** | Expected excess returns are proportional to standalone volatility ($\mu_i \propto \sigma_i$), so maximizing $\frac{w^\top \sigma}{\sqrt{w^\top \Sigma w}}$ is optimal. | $\max_w\; \frac{\sum_i w_i \sigma_i}{\sqrt{w^\top \Sigma w}}$ | Net CAGR -2.81%, Sharpe 0.049, maximum drawdown -73.5%, and annual traded notional 2.45x. |
| **Risk Parity (RP)** | Expected returns are unforecastable and risk should be equalized across marginal variance contributions. | Equalize $w_i (\Sigma w)_i$ across eligible assets | Net CAGR 7.53%, Sharpe 0.322, maximum drawdown -50.7%, and annual traded notional 0.97x. |

The eligible 1/N is the primary benchmark. The FM top-25 and top-20 equal-weight controls use the same pool, fees, and fill model, with net Sharpe 0.460 and 0.543. The common BL scale $\tau$ cancels from the posterior mean. Allocation uses the original covariance.

### 3.2 A-Share Institutional Constraints & Turnover Penalty

- **Market assumption:** Real-world China A-share long-only mandates face strict short-sale constraints, single-stock concentration limits, daily suspension/blacklist exclusions, and meaningful round-trip trading costs.
- **Modeling decision:**
  1. **Shared feasibility set:** $w_i \ge 0$, $\sum_i w_i = 1$, and a **10% single-name cap** ($w_i \le 0.10$) applied to optimized targets, with zero target weight for assets flagged in `BLACKLIST.pkl`, `UNTRADABLE.pkl`, or post-delisting `300330.SZ`.
  2. **L1 turnover-penalized MVO (`c = 0.001`):** Adding $c \sum_i |w_i - w_{i,\text{ref}}|$ to the MVO objective—where $w_{i,\text{ref}}$ is the actual drifted stock weight marked through the decision month's close (with cash included in NAV)—directly bridges optimization and transaction costs ([`mvo-turnover/performance_summary.csv`](../part4_evaluation/reports/final-reviewed/experiments/mvo-turnover/performance_summary.csv)).
- The L1 penalty reduces annual traded notional from 7.90x to 6.16x. Net Sharpe moves from 0.406 to 0.409, with a paired gap interval of [−0.032, +0.048].

---

## Part 4 — Execution, Fat-Tail Risk & Statistical Inference Assumptions

### 4.1 Causal Delayed Execution (`next_month_close`)

- **Market assumption:** Month-end risk matrices, descriptors, and exclusion flags depend on the final trading close of month `t` and cannot be observed, optimized, and traded simultaneously at that same close.
- **Modeling decision:** Part 4 implements causal delayed execution (`run_close_backtest` in [`backtest.py`](../src/sta4020_project/part4/backtest.py), verified by [`test_delayed_execution.py`](../tests/test_delayed_execution.py)):
  1. Target weights are frozen after month `t`'s final trading close.
  2. Orders execute at the **first trading session close of month `t+1`** (first rebalance on `2015-01-05` after the `2014-12-31` decision).
  3. Each calendar month's return splits into two mark-to-market legs: pre-trade drifted holdings through the execution close, and post-trade holdings from the execution close to month-end.
- **Boundary:** Because the dataset lacks intraday order-submission and vendor-publication timestamps, the simulation assumes month-end inputs are ready before the next session's closing-auction cutoff.

### 4.2 Microstructure Frictions & Delisting Settlement

- **Market assumption:** Suspended or limit-locked A-shares cannot be traded on rebalance day; newly blacklisted names cannot be bought; transaction fees reduce investable capital nonlinearly; uninvested cash earns zero rather than borrowing leverage.
- **Modeling decision:**
  - At the execution close, stocks flagged in `UNTRADABLE.pkl` or lacking a valid price quote **freeze their existing holdings** (carried at last valid adjusted close for valuation only); new `BLACKLIST.pkl` flags block purchases (`_delayed_rebalance`).
  - Frozen holdings consume capital. Allowed targets are reduced only when their total exceeds the available budget after fees. Idle cash earns zero.
  - Base **10 bp/side** fees are **cash-funded** and solved nonlinearly via **Brent's method** (`scipy.optimize.brentq`, `xtol = 1e-14`), then stress-tested across **0, 10, 30, and 50 bp** one-way.
  - At the May 2023 decision, remaining `300330.SZ` exposure is booked as a separate marked cash settlement at the June rebalance outside market turnover.
- **Empirical evidence:** In [`execution.csv`](../part4_evaluation/reports/final-reviewed/tables/execution.csv) and [`REPORT.md`](../part4_evaluation/reports/final-reviewed/REPORT.md):
  - Frozen holdings occurred in `45` to `62` of the `116` months across strategies (maximum executed single-name weight drifted up to `13.3%–16.7%` despite the `10%` target cap).
  - At 50 bp per side, MVO and 1/N both have Sharpe near 0.318.

### 4.3 Non-Normal Fat-Tailed Returns & Serial Dependence in Statistical Inference

- **Market assumption:** Monthly A-share portfolio returns exhibit heavy left tails (e.g., 2015 crash, 2018 de-risking, 2022–2024 drawdowns), skewness, and volatility clustering. Classical Gaussian Sharpe tests (such as the asymptotic Memmel $z$-test) assume i.i.d. normal returns and therefore understate tail risk and sampling uncertainty.
- **Modeling decision:** Evaluation in [`metrics.py`](../src/sta4020_project/part4/metrics.py), [`stats.py`](../src/sta4020_project/part4/stats.py), and [`attribution.py`](../src/sta4020_project/part4/attribution.py) pairs the five course-mandated headline metrics (**Annualized Return, Annualized Volatility, Sharpe Ratio, Calmar Ratio, Maximum Drawdown**) with tail-aware and dependence-robust diagnostics:
  1. **Historical 95% Expected Shortfall (ES):** average signed loss across the worst `5%` of monthly net returns with fractional boundary weighting (at $T = 116$, covering $5.8$ months of probability mass; Acerbi & Tasche, 2002), alongside **Worst Monthly Loss**.
  2. **Paired Circular Block Bootstrap Sharpe-Difference CIs:** `4,000` paired draws (seed `0`) on net monthly excess returns at block lengths of **6 months** (main), **3 months**, and **12 months** (sensitivity), preserving both cross-strategy correlation and temporal dependence (following the block-bootstrap framework of Ledoit & Wolf, 2008; legacy Memmel $z$/$p$ retained in CSV for reference).
  3. The ledger splits realized gross active returns before and after fills. Forecast tilt is reported as an ex-ante diagnostic with a residual. Maximum drawdown includes initial NAV.
- **Empirical evidence:**
  - MVO's Sharpe advantage against 1/N is +0.075, with a paired 6-month 95% interval of `[-0.123, +0.268]`.
  - Peak frozen weights were 68.5% for MVO and 75.3% for 1/N at the February 3, 2020 close.
  - MVO's annualized gross active mean was 3.92 percentage points, with −0.98 points before fills and +4.90 after fills. Incremental fees reduced the gap by about 0.69 points.
