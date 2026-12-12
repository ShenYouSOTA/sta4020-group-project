#import "final_tables.typ": *

#set document(
  title: "Forecasting and Allocating Across 50 China A-Shares",
  author: "Junhan Fu, Jingyue Wang, Ming Gao",
)
#set page(
  "a4",
  margin: (x: 18mm, top: 16mm, bottom: 18mm),
  footer: context align(
    right,
    text(8.5pt, fill: rgb("#526471"))[STA4020 Final Report · Fall 2026 · Page #counter(page).display("1 / 1", both: true)],
  ),
)
#set text(font: "Libertinus Serif", size: 10.5pt, fill: rgb("#172a35"), lang: "en")
#set par(leading: 0.62em, spacing: 0.78em, justify: true)
#show heading: set text(font: "Liberation Sans", fill: rgb("#17465a"))
#show heading.where(level: 1): set block(above: 14pt, below: 7pt)
#show heading.where(level: 2): set block(above: 10pt, below: 5pt)
#let label(body) = text(font: "Liberation Sans", size: 8.5pt, fill: rgb("#17465a"), weight: "bold", body)
#let note(body) = text(size: 8.8pt, fill: rgb("#526471"), body)
#let fig(name, width: 92%) = image(final-dir + "figures/" + name + ".png", width: width)

#let perf = model-row(mvo)
#let ew = model-row(benchmark)
#let bl-row = model-row(bl)
#let gmv-row = model-row(gmv)
#let maxdiv-row = model-row(maxdiv)
#let rp-row = model-row(rp)
#let against = records("versus_benchmark")
#let mvo-test = find(against, "", mvo)
#let maxdiv-test = find(against, "", maxdiv)
#let bootstrap = mvo-test.keys().contains("Sharpe 95% CI low (6m)")
#let headline-gap = stat(perf, "Annualized return") - stat(ew, "Annualized return")
#let gaps = records("return_attribution")
#let mv-gap = find(gaps, "model", mvo)
#let maxdiv-gap = find(gaps, "model", maxdiv)
#let decomposition = records("risk_decomposition")
#let mv-risk = find(decomposition, "model", mvo)
#let rp-risk = find(decomposition, "model", rp)
#let ew-risk = find(decomposition, "model", benchmark)
#let risk-b-gmv = risk.find(row => row.method == "B" and row.model == gmv)
#let risk-b-bl = risk.find(row => row.method == "B" and row.model == bl)
#let risk-b-maxdiv = risk.find(row => row.method == "B" and row.model == maxdiv)
#let risk-b-mvo = risk.find(row => row.method == "B" and row.model == mvo)
#let execution = records("execution")
#let mv-exec = find(execution, "Model", mvo)
#let ew-exec = find(execution, "Model", benchmark)
#let method-returns = records("risk_portfolios")
#let costs = records("cost_sensitivity")
#let allocation = records("portfolio_sensitivity")
#let rp-test = find(against, "", rp)
#let style = records("style_attribution")
#let mvo-liquidity = style.find(row => row.model == mvo and row.factor == "liquidity")
#let penalty-turnover-reduction = 1 - float(mv-pen.annual_turnover) / stat(perf, "Annual turnover")

#label[STA4020 · STATISTICAL MODELING IN FINANCIAL MARKETS · FALL 2026]
#v(6pt)
#text(22pt, weight: "bold")[Forecasting and Allocating Across 50 China A-Shares]
#v(2pt)
#text(11.5pt, fill: rgb("#526471"))[Out-of-Sample Expected Return, Barra-Style Risk, and Constrained Portfolio Construction (January 2015 – August 2024)]
#v(4pt)
#text(10pt, fill: rgb("#17465a"), weight: "bold")[#group-members]
#v(8pt)

#text(9pt, text-table(("Part", "Report Section", "Author and Primary Contribution"), (.55fr, 1.25fr, 2.7fr), team))
#note[All tables and figures bind directly to reproducible run #raw(manifest.tag) (`manifest.json`).]
#v(6pt)

= 1. Introduction

China A-share portfolios combine four problems: noisy return forecasts, unstable covariance estimates, constrained allocation, and evaluation under trading frictions. Trading halts, price limits, and heavy-tailed returns make naive plug-in portfolios difficult to implement.

We use rolling rank-based Fama–MacBeth forecasts and an eight-style Barra model fitted on 800 A-shares. We compare five allocators under a 10% target cap, delay fills to the next session close, charge 10 bp per side, and evaluate downside risk with historical Expected Shortfall (ES).

Across #manifest.months realized months (January 2015–August 2024) on 50 fixed A-shares, MVO delivered net compound annual growth (CAGR) of *#pct(perf.at("Annualized return"))*, Sharpe *#score(perf.at("Sharpe ratio"))*, and Calmar *#score(perf.at("Calmar ratio"))*. The eligible 1/N benchmark delivered #pct(ew.at("Annualized return")), #score(ew.at("Sharpe ratio")), and #score(ew.at("Calmar ratio")), respectively. The #pp(headline-gap) CAGR lead came with higher volatility and turnover. The paired six-month block-bootstrap 95% interval for the Sharpe gap is #sharpe-ci(mvo-test, 6). Ranking the same stocks by FM forecasts and equal-weighting the top 25 yielded Sharpe #score(rank25.sharpe_ratio), which makes it important to test the optimizer separately from the forecast. A fixed L1 turnover penalty reduced MVO turnover by #pct(penalty-turnover-reduction).

= 2. Expected Return Model

== Financial Market Assumptions and Feature Engineering

We assume time-varying cross-sectional premia. Rank normalization limits outlier influence, and multiple-testing control reduces false discoveries. Price signals use the penultimate close and accounting descriptors enter with a lag.

At the penultimate close, eligible stocks have a valid price, positive prior capitalization, 12 prior monthly returns, and no trading restriction. The 11 candidates cover log size, traded value, daily and weekly volatility, four momentum or reversal horizons, month-to-signal return, a first PCA loading, and residual volatility after three PCs. We convert each characteristic $x_(i,t)$ to a standardized mid-rank:
$ u_(i,t) = ("rank"(x_(i,t)) - 0.5) / N_t, quad z_(i,t) = sqrt(12) (u_(i,t) - 0.5), $
with missing regression entries filled at $0$.

We train on 72 months of mature labels (an October feature row can use November returns for a December signal). Spearman IC requires 100 stock pairs per month and 48 valid months. We use 1,999 six-month circular block draws and Benjamini–Yekutieli FDR control at $q <= 0.10$. For the screened subset $cal(S)_t$, each cross-section winsorizes returns at 1% and 99% and fits ridge slopes with $alpha = 0.10$.
$ hat(beta)_s = (1 / N_s tilde(Z)_s^T tilde(Z)_s + alpha I)^(-1) (1 / N_s tilde(Z)_s^T tilde(r)_(s+1)), quad hat(gamma)_s = overline(tilde(r))_(s+1) - overline(z)_s^T hat(beta)_s, $
where $tilde(Z)_s$ is centered cross-sectionally. Averaging the 72 monthly intercepts and slopes yields next-month forecasts $hat(mu)_(i,t) = overline(gamma)_t + z_(i,t)^T overline(beta)_t$.

== Baseline Comparison, Lagged Accounting Test, and Implementation

On December 30, 2014, six predictors passed the BY screen (market cap, 21-day value, 8-week momentum, month-to-signal return, 5-day return, and PCA residual volatility). We ranked 2,178 eligible A-shares to freeze the 50-stock universe, which includes later-delisted `300330.SZ`. Monthly forecasts retained 5–9 factors, filled missing pool signals with the training common mean, and reproduced notebook exports within $10^(-9)$. We compared the 11-candidate FM model with trailing 72-month historical means and an extension adding six accounting descriptors lagged by one month (book-to-market, earnings yield, ROIC, gross profitability, accruals, and leverage). IC comparisons use the same fresh, eligible stocks (at least #selection.minimum_matched_assets per month).

#text(9pt, grid-table(
  ("Forecast Model", "Rank IC", "ICIR", "High-Cov. IC", "MVO CAGR", "MVO Sharpe", "MVO Calmar", "MVO Max DD"),
  (1.45fr, .75fr, .68fr, .85fr, .82fr, .82fr, .82fr, .85fr),
  return-rows,
))
#note[IC and ICIR use identical fresh, month-end eligible stocks. Portfolio columns report net delayed-close MVO results under Model B covariance and 10 bp per-side costs.]

The original FM model had higher Rank IC than historical means and serves as the fixed forecast for the main allocator comparison. The full-window accounting-extension figures above are descriptive. We separately used the first #promotion.months realized months, through #promotion.last_realization, to test for a positive paired IC interval, a positive IC gain in higher-coverage months, and at least as high a net MVO Sharpe. The development IC gain was #num(promotion.ic_gain, digits: 4) (95% CI [#num(promotion.ic_gain_ci95.at(0), digits: 4), #num(promotion.ic_gain_ci95.at(1), digits: 4)]). The rule selected #upper(promotion.selected). Its net MVO Sharpe on the subsequent #selection.evaluation_months months was #score(holdout.Sharpe), with an interval of #sharpe-ci(holdout, 6) for the gap versus 1/N. This is a retrospective chronological holdout within the available data.

= 3. Covariance Model

== Financial Market Assumptions and Mathematical Formulation

With 50 stocks and 1,275 free covariance entries, the expanding Sample estimator is rank deficient at 27 origins. Model B uses the market, eight style factors (Size, Value, Momentum, Reversal, Residual Volatility, Liquidity, Quality, Leverage), and stock-specific variance. We compare it with Ledoit–Wolf, expanding Sample, and a 50-stock WLS factor model (Model A). Model B has 119 initial factor months, versus 23 for Model A.

Model B selects the 800 highest-cap Shanghai and Shenzhen stocks with complete styles (235 fits). We log-transform size and liquidity, sign-align reversal and accruals, and clip descriptors at $"median" plus.minus 5 times 1.4826 times "MAD"$. We center styles by market cap and scale by their equal-weight sample standard deviation.
$ x_(i,k,t) = (d_(i,k,t) - overline(d)^"cap"_(k,t)) / s_(k,t). $
Fixed-pool exposures $X_t in RR^(50 times 10)$ map into these identical coordinates, imputing missing fixed-pool styles at the broad median. Vendor data lack industry codes, collapsing the industry block to a zero-constrained market intercept. Next month's excess returns $r^"ex"_(t+1)$ (net of monthly compounded daily risk-free rates) are fitted via constrained WLS with weights $W_t = "diag"(sqrt("mcap"_(i,t)))$:
$ hat(f)_(t+1) = (X_t^T W_t X_t)^(-1) X_t^T W_t r^"ex"_(t+1) quad "subject to" quad hat(f)_("ind",t+1) = 0, $
yielding factor returns $hat(f)_(t+1)$ and fixed-pool residuals $hat(u)_(t+1) = r^"ex"_(t+1) - X_t hat(f)_(t+1)$. At each origin $t$, expanding sample factor covariance $hat(F)_t$ and expanding fixed-pool residual variances $hat(s)_t^2$ (from January 2013) assemble the one-month stock covariance forecast:
$ hat(Sigma)_t = X_t hat(F)_t X_t^T + "diag"(hat(s)_t^2). $
From May 2023 onward, delisted `300330.SZ` receives zero factor exposure and frozen pre-delisting specific variance so optimizers never mistake zero post-delisting vendor returns for zero risk.

== Conditioning Diagnostics and Risk Calibration

Model B is strictly positive definite at all 116 origins (minimum eigenvalue `0.00316`), with modest style collinearity (maximum monthly VIF `3.36`, maximum median pairwise style correlation `0.36`, maximum top-five trace share `69.7%`). For calibration, we use the same eligible 1/N target weights for every risk model and hold the weights fixed over each matched month when constructing the realized return.

#text(9pt, grid-table(
  ("Risk Model", "PD Mos.", "Pred. Vol.", "Gross Vol.", "QLIKE", "MZ Joint p", "Bias p", "Ljung–Box Q(6) p"),
  (1.15fr, .75fr, .85fr, .85fr, .78fr, .82fr, .72fr, 1.0fr),
  risk-rows,
))
#note[Predicted volatility is $sqrt(12 times overline(hat(sigma)^2_t))$. Lower QLIKE is better. MZ tests intercept $= 0$ and slope $= 1$ with HAC errors. Bias $p$ tests zero mean normalized error. $Q(6)$ tests residual autocorrelation. Executed portfolios are evaluated separately.]

Model B eliminates Sample's 27 rank-deficient origins and gives a QLIKE similar to Sample and lower than Model A and Ledoit–Wolf. Model B predicts higher 1/N volatility than realized. An expanding window retains high-volatility regimes, and all four estimators show significant Ljung–Box $Q(6)$ results ($p < 0.001$), consistent with residual volatility clustering. Evaluating calibration only on 1/N also overstates fit: under Model B, optimized portfolios that tilt toward lower-predicted-risk directions reject the Mincer–Zarnowitz joint test at the 1% level (GMV #pexpr(risk-b-gmv.mz_joint_p), BL #pexpr(risk-b-bl.mz_joint_p), MaxDiv #pexpr(risk-b-maxdiv.mz_joint_p); MVO #pexpr(risk-b-mvo.mz_joint_p)). With identical FM forecasts, executed MVO Sharpe ratios were #((("Sample", "Sample"), ("Ledoit–Wolf", "Ledoit–Wolf"), ("A", "Model A"), ("B", "Model B")).map(pair => { let row = method-returns.find(row => row.method == pair.at(0) and row.model == mvo); score(row.at("Sharpe ratio")) + " (" + pair.at(1) + ")" }).join(", ")). We use Model B as the primary input for its conditioning, long 800-stock factor history, and interpretable risk decomposition.

= 4. Portfolio Construction

== Allocation Paradigms, Constraints, and Mathematical Formulation

MVO uses FM return estimates directly. Black–Litterman shrinks them toward equilibrium. GMV, MaxDiv, and Risk Parity rely on covariance alone.

The eligible universe $cal(E)_t$ excludes monthly flagged or delisted names. All five methods use the same fully invested, long-only target set.
$ cal(W)_t = { w in RR^(N_t) : sum_(i=1)^(N_t) w_i = 1, quad 0 <= w_i <= 0.10 forall i in cal(E)_t }, $
with ineligible assets set to zero. Using symmetrized monthly $hat(Sigma)_t$ (eigenvalues floored at $10^(-10)$) and standalone volatilities $sigma_(i,t) = sqrt((hat(Sigma)_t)_(i i))$, the core optimization programs (baseline risk aversion $lambda = 5$) are:
$ w^"MVO"_t = arg max_(w in cal(W)_t) (w^T hat(mu)_t - lambda / 2 w^T hat(Sigma)_t w), quad w^"GMV"_t = arg min_(w in cal(W)_t) w^T hat(Sigma)_t w, $
$ w^"MaxDiv"_t = arg max_(w in cal(W)_t) (w^T sigma_t) / sqrt(w^T hat(Sigma)_t w), quad w^"RP"_t = arg min_(w in cal(W)_t) sum_(i=1)^(N_t) ((w_i (hat(Sigma)_t w)_i) / (w^T hat(Sigma)_t w) - 1 / N_t)^2. $
For *Black–Litterman*, equilibrium excess returns $Pi_t = lambda hat(Sigma)_t w_(M,t)$ use equal weights on eligible names (also tested with market-cap weights). The absolute FM views $Q_t = hat(mu)_t - r_(f,t) bold(1)$ use $P = I$. With $Omega_t = 2 tau "diag"(hat(Sigma)_t)$ and a prior covariance $tau hat(Sigma)_t$, the common scale $tau$ cancels from the posterior mean:
$ hat(mu)_("BL",t) = r_(f,t) bold(1) + Pi_t + hat(Sigma)_t (hat(Sigma)_t + 2 "diag"(hat(Sigma)_t))^(-1) (Q_t - Pi_t). $
We use this posterior mean with the original $hat(Sigma)_t$ in MVO rather than the posterior predictive covariance $hat(Sigma)_t + M_t$ (which scales with an explicit $tau$); keeping the covariance input identical across allocators isolates mean shrinkage from the equilibrium prior and fixed relative view-error scale.
To internalize trading friction, we also test an L1 turnover-penalized MVO feeding marked post-trade stock weights $w^"ref"_t$ (as fractions of total NAV including cash) from Part 4 back into Part 3:
$ w^"MVO-pen"_t = arg min_(w in cal(W)_t) (-w^T hat(mu)_t + lambda / 2 w^T hat(Sigma)_t w + c sum_(i in cal(E)_t) |w_i - w^"ref"_(i,t)|), quad c = 0.001, $
linearized via auxiliary trade variables in SLSQP.

== Implementation, Input Interaction, and Sensitivity

MVO uses both return and covariance inputs. With a full-investment constraint, subtracting $r_(f,t)$ shifts the objective by a constant and leaves its optimum unchanged. GMV, MaxDiv, and Risk Parity use only the covariance matrix. GMV minimizes overall variance, MaxDiv rewards standalone volatility relative to portfolio volatility, and Risk Parity targets equal Euler contributions to portfolio variance. We compare MVO with equal weights on the top 25 eligible FM scores (top 20 as an exploratory sensitivity). They share the FM signal and fills with MVO while differing in breadth, concentration, and magnitude weighting, serving as a simple ranking reference rather than a strict covariance ablation.

We solve the five objectives via SciPy's SLSQP with analytic gradients (`ftol` $= 10^(-12)$, 2,000 maximum iterations) from uniform weights. Sensitivities over $lambda in {2, 5, 10}$ and BL priors show how the strength of the return tilt affects turnover and risk. In this sample, the uniform BL prior achieved higher net Sharpe than the market-cap prior across the tested risk aversions.

#let alloc-rows = (2, 5, 10).map(aversion => {
  let uniform = allocation.find(row => row.model == bl and row.prior == "Uniform" and int(row.aversion) == aversion)
  let cap = allocation.find(row => row.model == bl and row.prior == "Market cap" and int(row.aversion) == aversion)
  let mv = allocation.find(row => row.model == mvo and row.prior == "Uniform" and int(row.aversion) == aversion)
  (
    str(aversion),
    pct(mv.at("Annualized return")),
    score(mv.at("Sharpe ratio")),
    score(mv.at("Calmar ratio")),
    score(uniform.at("Sharpe ratio")),
    score(cap.at("Sharpe ratio")),
  )
})
#text(9pt, grid-table(
  ("Risk Aversion λ", "MVO CAGR", "MVO Sharpe", "MVO Calmar", "BL Uniform Sharpe", "BL Cap Sharpe"),
  (1.0fr, .95fr, .95fr, .95fr, 1.2fr, 1.1fr),
  alloc-rows,
))

= 5. Performance Evaluation and Critical Analysis

== Delayed Execution and Fat-Tail Evaluation

Targets are formed after the month's final close, with fills simulated at the next month's first trading close (January 5, 2015, for the first rebalance). Calendar-month returns compound old holdings until execution and the filled portfolio thereafter. Missing or blocked quotes freeze existing shares, and new blacklist flags prohibit purchases. The simulator keeps frozen shares and reduces remaining allowed targets only if their desired notionals exceed cash and proceeds available after fees. Uninvested cash earns zero. The May 2023 delisting proxy settles separately from market turnover. Each market leg pays 10 bp on traded notional. Every comparison uses these same rules. Maximum drawdown includes initial NAV, also within each subperiod. Historical 95% ES averages the worst 5% of net monthly losses with fractional weight at the cutoff.

#text(8.6pt, grid-table(performance-headers, performance-widths, performance-rows))
#note[116 realized months (Jan 2015–Aug 2024), 50 A-shares, 10% cap, next-session close fills, 10 bp/side. Calmar $= frac("Net CAGR", |"Max DD"|)$; ES 95% covers #num(float(manifest.months) * 0.05, digits: 1) worst-month mass. Turnover is annualized two-way drifted notional; CSV cumulative cost sums monthly fee fractions.]

#v(4pt)
#grid(
  columns: (1fr, 1fr),
  gutter: 10pt,
  fig("wealth", width: 100%),
  fig("rolling_sharpe", width: 100%),
)
#note[Left: Net cumulative wealth of 1 unit (10 bp/side). Right: Rolling 24-month net Sharpe ratios across 2015–2024 market regimes.]
#v(4pt)

We use 4,000 paired six-month circular block-bootstrap draws and Newey–West HAC alpha $t$-statistics against 1/N.

#let sig = models.slice(0, 5).map(model => {
  let row = find(against, "", model)
  let gap = find(gaps, "model", model)
  let sharpe = if bootstrap {
    (score(row.at("Sharpe difference")), sharpe-ci(row, 6))
  } else { (score(row.at("p-value")),) }
  (
    names.at(model),
    pp(row.at("Excess annualized return")),
    ..sharpe,
    score(row.at("Alpha t-statistic")),
    pp(gap.annual_net_gap_ci_low) + " to " + pp(gap.annual_net_gap_ci_high),
  )
})
#let sharpe-headings = if bootstrap { ("Sharpe Gap", "Sharpe 95% CI (6m)") } else { ("Memmel p",) }
#let sharpe-widths = if bootstrap { (.8fr, 1.35fr) } else { (.8fr,) }
#block(breakable: false, text(8.8pt, grid-table(
  ("Strategy", "CAGR Gap", ..sharpe-headings, "Alpha t (HAC)", "Net Active Mean 95% CI"),
  (1.45fr, .82fr, ..sharpe-widths, .9fr, 1.45fr),
  sig,
)))

== Critical Analysis: Drivers, Frictions, and Applicability

*Return drivers.* MVO earned an annualized arithmetic gross active mean of #pp(mv-gap.gross_gap). Using the execution ledger, #pp(mv-gap.pre_trade_gap_annualized) accrued before the fill and #pp(mv-gap.post_trade_gap_annualized) after it, including compounding. Incremental fee drag was #num(100 * float(mv-gap.incremental_cost_drag), digits: 2) percentage points. The target weights imply an ex-ante FM tilt of #pp(mv-gap.signal_annualized), with a forecast and execution residual of #pp(mv-gap.forecast_residual_annualized). The tilt measures forecast alignment by construction. In the descriptive style regression, the liquidity loading was #score(mvo-liquidity.loading) (HAC $t = #score(mvo-liquidity.hac_t)$). The paired Sharpe interval #sharpe-ci(mvo-test, 6) leaves the sign of MVO's advantage over 1/N unresolved.

*Allocation beyond the signal.* Top-25 equal weight delivered CAGR #pct(rank25.annualized_return) and Sharpe #score(rank25.sharpe_ratio), beating 1/N by +#score(rank25-ew.at("Sharpe difference")) (pointwise 6m CI #sharpe-ci(rank25-ew, 6)); against MVO, the interval is #sharpe-ci(rank25-test, 6). In this 50-stock sample, simple FM ranking shows positive evidence vs. 1/N while MVO's incremental value remains uncertain. Exploratory top-20 delivered #pct(rank20.annualized_return) and Sharpe #score(rank20.sharpe_ratio) (vs. MVO #sharpe-ci(rank20-test, 6)). GMV earned Sharpe #score(gmv-row.at("Sharpe ratio")). MaxDiv loaded against FM forecasts (ex-ante tilt #pp(maxdiv-gap.signal_annualized)), and its Sharpe-gap interval versus 1/N is #sharpe-ci(maxdiv-test, 6). Risk Parity stayed close to 1/N (tracking error #pct(rp-test.at("Tracking error"), digits: 2)) with nearly identical tail risk (ES 95% #pct(rp-row.at("Monthly historical ES 95%")) vs. #pct(ew.at("Monthly historical ES 95%")) for 1/N). Although SLSQP equalizes asset-level volatility contributions, common factors account for #pct(rp-risk.factor_variance_share) of Risk Parity's modeled variance (versus #pct(ew-risk.factor_variance_share) for 1/N), showing that asset-level risk parity does not diversify systematic factor risk or left-tail losses. Common factors account for #pct(mv-risk.factor_variance_share) of MVO's modeled variance at execution. BL achieved a maximum drawdown of #pct(bl-row.at("Maximum drawdown")) at turnover #num(bl-row.at("Annual turnover"), digits: 2)x. Its equilibrium prior and view-error weighting attenuated FM tilts.

*Regimes and costs.* MVO total return in 2021–2022 was #pct(subperiod(subperiod-mvo, "2021-2022 drawdown").total_return) versus #pct(subperiod(subperiod-ew, "2021-2022 drawdown").total_return) for 1/N. In 2018, MVO returned #pct(subperiod(subperiod-mvo, "2018 de-risking").total_return) with a #pct(subperiod(subperiod-mvo, "2018 de-risking").max_drawdown) drawdown measured from the start of the subperiod. The cost sweep illustrates how implementation can erode the gross advantage.

#let cost-rows = ("0.0", "10.0", "30.0", "50.0").map(cost => {
  let mv = costs.find(row => row.cost_bps == cost and row.Model == mvo)
  let base = costs.find(row => row.cost_bps == cost and row.Model == benchmark)
  let blc = costs.find(row => row.cost_bps == cost and row.Model == bl)
  (
    cost + " bp",
    pct(mv.annualized_return),
    pct(base.annualized_return),
    score(mv.sharpe_ratio),
    score(blc.sharpe_ratio),
    score(base.sharpe_ratio),
  )
})
#text(9pt, grid-table(
  ("One-Way Cost", "MVO CAGR", "1/N CAGR", "MVO Sharpe", "BL Sharpe", "1/N Sharpe"),
  (1.0fr, .95fr, .95fr, .95fr, .95fr, .95fr),
  cost-rows,
))
The L1 turnover penalty ($c = 0.001$) changes MVO turnover from #num(perf.at("Annual turnover"), digits: 2)x to #num(mv-pen.annual_turnover, digits: 2)x, net Sharpe from #score(perf.at("Sharpe ratio")) to #score(mv-pen.sharpe_ratio), and ES 95% from #pct(perf.at("Monthly historical ES 95%")) to #pct(mv-pen.historical_es_95). The Sharpe difference versus the unpenalized path has a 95% interval of #sharpe-ci(mv-pen-test, 6). The reduction in traded notional is the clearest effect.

*Practical limits.* MVO and 1/N had frozen holdings in #mv-exec.MonthsWithFrozenHoldings and #ew-exec.MonthsWithFrozenHoldings months, respectively. MVO's largest frozen share was #pct(mv-exec.MaxFrozenWeight) at the #mv-exec.MaxFrozenExecutionDate close. Its maximum executed stock weight was #pct(mv-exec.MaxExecutedWeight), reflecting drift and frozen shares around a 10% target cap. This study tests allocation within a signal-selected fixed pool. Closing quotes and trading flags approximate execution—sizing fills at observed execution closes rather than fixed pre-auction share counts—with no historical order-size, queue, or price-impact data. Vendor release times and restatements are unavailable, and the chronological holdout was designed retrospectively. Bootstrap Sharpe CIs are pointwise without multiple-testing adjustment, and 95% ES rests on #num(float(manifest.months) * 0.05, digits: 1) worst months. Industry exposures could not be audited directly.

= 6. Conclusion

The FM model improved ranking over historical means in the fixed pool. Model B gives well-conditioned and interpretable forecasts, with calibration that still leaves serial dependence. The five allocators and ranking controls distinguish forecast alignment, risk exposure, and realized performance.

MVO's CAGR lead over 1/N coexists with a wide Sharpe interval, and a simple ranking allocation achieved a higher point estimate than MVO. Fee sensitivity and extreme monthly losses matter for the strength of either claim. A fixed turnover penalty cut trade size materially. Point-in-time vendor data, dynamic volatility forecasts, and an untouched future evaluation window would strengthen the comparison.
