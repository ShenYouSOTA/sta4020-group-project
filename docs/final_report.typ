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
#let execution = records("execution")
#let mv-exec = find(execution, "Model", mvo)
#let ew-exec = find(execution, "Model", benchmark)
#let method-returns = records("risk_portfolios")
#let costs = records("cost_sensitivity")
#let allocation = records("portfolio_sensitivity")
#let fm-hc = records("high_coverage_portfolios").find(row => row.forecast == "fm" and row.model == mvo)
#let ext-hc = records("high_coverage_portfolios").find(row => row.forecast == "extended" and row.model == mvo)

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

Out-of-sample equity portfolio construction couples four statistical problems: forecasting noisy cross-sectional returns, estimating a well-conditioned covariance matrix when asset counts rival sample length, translating estimates into constrained weights without amplifying estimation error, and evaluating realized wealth under market frictions. In China A-shares, these challenges are magnified by retail-driven reversals, volatility regimes, trading halts and price limits, restricted short selling, and heavy-tailed monthly returns. Naive plug-in Markowitz optimization routinely fails under these conditions because noisy means and rank-deficient covariances generate concentrated, high-turnover portfolios.

Our four-part pipeline makes its financial market assumptions explicit at every stage. Part 1 assumes A-share return predictability is cross-sectional, time-varying, and heavy-tailed rather than stationary per stock, motivating a rolling 72-month rank-standardized Fama–MacBeth ridge model with false-discovery-rate screening. Part 2 assumes co-movement obeys a low-dimensional factor structure priced across the broad market, motivating a Barra-style eight-style risk model estimated on the 800 largest liquid A-shares. Part 3 tests five long-only allocators—Mean–Variance Optimization (MVO), Black–Litterman (BL), Global Minimum Variance (GMV), Maximum Diversification (MaxDiv), and Risk Parity (RP)—under a 10% single-name cap. Part 4 enforces causal next-session close execution with 10 bp per-side cash-funded costs and evaluates fat-tailed outcomes via Historical 95% Expected Shortfall (ES) and paired circular block-bootstrap inference.

Across #manifest.months realized months (January 2015–August 2024) on 50 fixed A-shares, MVO delivered a net compound annual growth rate (CAGR) of *#pct(perf.at("Annualized return"))*, Sharpe ratio of *#score(perf.at("Sharpe ratio"))*, and Calmar ratio of *#score(perf.at("Calmar ratio"))*, versus #pct(ew.at("Annualized return")), #score(ew.at("Sharpe ratio")), and #score(ew.at("Calmar ratio")) for the eligible 1/N benchmark. This #pp(headline-gap) annual return lead came with higher volatility (#pct(perf.at("Annualized volatility")) vs. #pct(ew.at("Annualized volatility"))), steeper turnover (#num(perf.at("Annual turnover"), digits: 2)x vs. #num(ew.at("Annual turnover"), digits: 2)x), and wide uncertainty: the Sharpe gap of #score(mvo-test.at("Sharpe difference")) carries a six-month block-bootstrap 95% confidence interval of #sharpe-ci(mvo-test, 6). Adding an L1 turnover penalty ($c = 0.001$) cuts MVO turnover by 22% while improving Sharpe to 0.401 and Calmar to 0.212. Sections 2–4 present the return, covariance, and allocation models; Section 5 evaluates performance and critically analyzes drivers; Section 6 concludes.

= 2. Expected Return Model

== Financial Market Assumptions and Feature Engineering

Our return model encodes four A-share market assumptions: (i) stock-level expected returns are non-stationary, so trailing individual averages suffer severe mean-reversion bias; (ii) cross-sectional market characteristics carry time-varying premia learnable across thousands of stocks; (iii) heavy-tailed predictors and overlapping regimes require rank normalization and multiple-testing control; and (iv) price signals are observable at the penultimate trading close, whereas accounting fundamentals carry reporting lags.

At month $t$'s penultimate trading close, we compute 11 candidate features across all eligible Shanghai and Shenzhen A-shares (valid price, tradable and non-blacklisted, positive prior market cap, and 12 consecutive prior monthly returns): prior market cap, 21-day average traded value, 63-day daily volatility, 12-week weekly volatility, 8-week momentum, 12–1 month momentum, month-to-signal return, 5-day return, prior-month return, first PCA loading, and residual volatility net of three principal components (from trailing 36-month returns). To neutralize outliers, each raw feature $x_(i,t)$ is mapped cross-sectionally to zero-centered, unit-variance mid-rank scores:
$ u_(i,t) = ("rank"(x_(i,t)) - 0.5) / N_t, quad z_(i,t) = sqrt(12) (u_(i,t) - 0.5), $
with missing regression entries filled at $0$.

Training uses a rolling 72-month window of strictly mature next-month labels (for a December signal, the newest feature row is October paired with November returns). For each candidate, we compute monthly Spearman Rank IC (requiring $>= 100$ stock pairs per month and $>= 48$ valid months), run 1,999 six-month circular block resamples to obtain two-sided $p$-values, and retain predictors passing Benjamini–Yekutieli (BY) FDR control at $q <= 0.10$. Within each training month $s$, target returns $r_(i,s+1)$ are winsorized at 1% and 99% to form $tilde(r)_(i,s+1)$, and slopes on the screened subset $cal(S)_t$ are estimated by cross-sectional ridge regression ($alpha = 0.10$):
$ hat(beta)_s = (1 / N_s tilde(Z)_s^T tilde(Z)_s + alpha I)^(-1) (1 / N_s tilde(Z)_s^T tilde(r)_(s+1)), quad hat(gamma)_s = overline(tilde(r))_(s+1) - overline(z)_s^T hat(beta)_s, $
where $tilde(Z)_s$ is centered cross-sectionally. Averaging the 72 monthly intercepts and slopes yields next-month forecasts $hat(mu)_(i,t) = overline(gamma)_t + z_(i,t)^T overline(beta)_t$.

== Baseline Comparison, Lagged Accounting Test, and Implementation

On December 30, 2014, six predictors passed the BY screen (market cap, 21-day value, 8-week momentum, month-to-signal return, 5-day return, and PCA residual volatility), ranking 2,178 eligible A-shares to lock our fixed 50-stock universe—retaining later delisted `300330.SZ` to avoid survivorship pruning. Monthly out-of-sample fits retained 5–9 factors, filled missing pool signals with the training common mean, and reproduced notebook exports within $10^(-9)$. We benchmarked 11-factor FM against trailing 72-month stock-level historical means and a pre-registered extension adding six 1-month-lagged accounting descriptors (book-to-market, earnings yield, ROIC, gross profitability, accruals, leverage) on identical fresh, eligible stocks (minimum #selection.minimum_matched_assets assets/month).

#text(9pt, grid-table(
  ("Forecast Model", "Rank IC", "ICIR", "High-Cov. IC", "MVO CAGR", "MVO Sharpe", "MVO Calmar", "MVO Max DD"),
  (1.45fr, .75fr, .68fr, .85fr, .82fr, .82fr, .82fr, .85fr),
  return-rows,
))
#note[IC and ICIR use identical fresh, month-end eligible stocks. Portfolio columns report net delayed-close MVO results under Model B covariance and 10 bp per-side costs.]

FM decisively outperforms the historical-mean baseline: individual trailing means yield negative Rank IC (`-0.065`, ICIR `-0.347`) and negative MVO CAGR (`-1.7%`, Sharpe `0.067`), confirming static extrapolation fails in A-shares, whereas 11-factor FM achieves `+0.127` Rank IC (ICIR `0.645`), MVO Sharpe #score(selection.fm_mvo_sharpe), and Calmar #score(perf.at("Calmar ratio")). An auxiliary Part 1 study of shallow gradient-boosted trees (depth 3, 60 rounds) found marginally lower RMSE but slightly lower Rank IC (`0.125` vs. `0.129`) with statistically indistinguishable returns, favoring linear FM ridge for parsimony. Adding six lagged accounting descriptors nudged Rank IC by #num(selection.ic_gain, digits: 4) (paired 95% block-bootstrap CI `[`#num(selection.ic_gain_ci95.at(0), digits: 4)`, `#num(selection.ic_gain_ci95.at(1), digits: 4)`]`; high-coverage gain #num(selection.high_coverage_ic_gain, digits: 4) across #selection.high_coverage_months months), but lowered net MVO Sharpe from #score(selection.fm_mvo_sharpe) to #score(selection.extended_mvo_sharpe) (and in higher-coverage years #selection.high_coverage_years.map(str).join(", "), Sharpe was #score(fm-hc.sharpe_ratio) vs. #score(ext-hc.sharpe_ratio)). Because our pre-registered gate required a positive CI and non-inferior Sharpe, we retained the 11-candidate FM model.

= 3. Covariance Model

== Financial Market Assumptions and Mathematical Formulation

Estimating a $50 times 50$ covariance matrix (1,275 free parameters) from an expanding balanced panel starting January 2013 leaves Sample covariance rank-deficient ($T < N$) across 27 of 116 origins and noisy thereafter. We therefore assume equity co-movement obeys a low-dimensional Barra-style cross-sectional factor structure priced across the broad market—combining a market factor with eight style factors (Size, Value, Momentum, Reversal, Residual Volatility, Liquidity, Quality, and Leverage)—plus uncorrelated idiosyncratic noise whose variance scales inversely with square-root market capitalization. We compare four monthly estimators: (i) expanding Sample covariance from January 2013, (ii) Ledoit–Wolf shrinkage toward a scaled identity, (iii) Factor Model A (narrow 50-stock WLS from January 2013; 23 initial months), and (iv) primary Factor Model B (broad 800-stock WLS from February 2005; 119 initial realized factor months).

In each formation month $t$, Model B selects the largest 800 Shanghai and Shenzhen stocks with positive market cap and complete styles (all 235 historical fits attained 800 names). Descriptors are logged for size (`mktcap`) and liquidity (`turnover_252`), sign-reversed for short-term reversal (`momentum_21`) and accruals (`accrual_to_asset_ttm`), and clipped monthly at $"median" plus.minus 5 times 1.4826 times "MAD"$; multi-field styles (Value, Quality) average standardized components. Using formation-month data on the 800-stock reference set, each style $k$ is centered by market-cap weights and scaled by equal-weighted sample standard deviation:
$ x_(i,k,t) = (d_(i,k,t) - overline(d)^"cap"_(k,t)) / s_(k,t). $
Fixed-pool exposures $X_t in RR^(50 times 10)$ map into these identical coordinates, imputing missing fixed-pool styles at the broad median. Vendor data lack industry codes, collapsing the industry block to a zero-constrained market intercept. Next month's excess returns $r^"ex"_(t+1)$ (net of monthly compounded daily risk-free rates) are fitted via constrained WLS with weights $W_t = "diag"(sqrt("mcap"_(i,t)))$:
$ hat(f)_(t+1) = (X_t^T W_t X_t)^(-1) X_t^T W_t r^"ex"_(t+1) quad "subject to" quad hat(f)_("ind",t+1) = 0, $
yielding factor returns $hat(f)_(t+1)$ and fixed-pool residuals $hat(u)_(t+1) = r^"ex"_(t+1) - X_t hat(f)_(t+1)$. At each origin $t$, expanding sample factor covariance $hat(F)_t$ and expanding fixed-pool residual variances $hat(s)_t^2$ (from January 2013) assemble the one-month stock covariance forecast:
$ hat(Sigma)_t = X_t hat(F)_t X_t^T + "diag"(hat(s)_t^2). $
From May 2023 onward, delisted `300330.SZ` receives zero factor exposure and frozen pre-delisting specific variance so optimizers never mistake zero post-delisting vendor returns for zero risk.

== Conditioning Diagnostics and Risk Calibration

Model B is strictly positive definite at all 116 origins (minimum eigenvalue `0.00316`), with modest style collinearity (max monthly VIF `3.36`, max median pairwise style correlation `0.36`, max top-five eigenvalue trace share `69.7%`). Evaluating all four risk matrices on the identical executed 1/N path isolates covariance calibration from optimizer weights:

#text(9pt, grid-table(
  ("Risk Model", "PD Mos.", "Pred. Vol.", "Gross Vol.", "QLIKE", "MZ Joint p", "Bias p", "Ljung–Box Q(6) p"),
  (1.15fr, .75fr, .85fr, .85fr, .78fr, .82fr, .72fr, 1.0fr),
  risk-rows,
))
#note[Calibrated on the identical executed 1/N path. Predicted volatility is $sqrt(12 times overline(hat(sigma)^2_t))$. Lower QLIKE is better. MZ tests intercept $= 0$, slope $= 1$ with HAC errors; Bias $p$ tests zero mean normalized error; $Q(6)$ tests residual autocorrelation.]

Model B eliminates Sample's 27 rank-deficient origins, improves 1/N QLIKE (`-3.561`) over Model A (`-3.537`) and Ledoit–Wolf (`-3.525`), and provides structural factor-versus-specific risk attribution. Both factor models overpredict average volatility (`42.0%` vs. `34.3%` for B on 1/N) because expanding covariance retains the high-volatility 2008 and 2015 regimes, and all four estimators show significant Ljung–Box $Q(6)$ $p$-values (`<0.001`), reflecting unmodeled volatility clustering. Paired with identical FM forecasts, net MVO Sharpe ratios were #((("Sample", "Sample"), ("Ledoit–Wolf", "Ledoit–Wolf"), ("A", "Model A"), ("B", "Model B")).map(pair => { let row = method-returns.find(row => row.method == pair.at(0) and row.model == mvo); score(row.at("Sharpe ratio")) + " (" + pair.at(1) + ")" }).join(", ")). Although shrinkage and sample matrices produced higher unadjusted MVO Sharpe in this 50-stock draw, Model B was pre-registered as primary for its guaranteed conditioning, 800-stock factor history, and attribution transparency.

= 4. Portfolio Construction

== Allocation Paradigms, Constraints, and Mathematical Formulation

Our five long-only allocation methods span the spectrum of belief in return predictability versus risk stability: *MVO* assumes FM forecasts carry exploitable alpha; *Black–Litterman* shrinks noisy views toward an equilibrium prior; *GMV* assumes returns are unforecastable and minimizes variance alone; *MaxDiv* assumes expected excess returns scale with standalone volatility; and *Risk Parity* equalizes marginal variance contributions without return inputs.

Let $cal(E)_t$ denote the eligible subset ($N_t = |cal(E)_t|$, excluding 0–9 names monthly via vendor `BLACKLIST.pkl`, `UNTRADABLE.pkl`, and `300330.SZ` post-delisting). Reflecting China A-share short-selling bans and concentration discipline, every strategy optimizes over the 10%-capped long-only simplex:
$ cal(W)_t = { w in RR^(N_t) : sum_(i=1)^(N_t) w_i = 1, quad 0 <= w_i <= 0.10 forall i in cal(E)_t }, $
with ineligible assets set to zero. Using symmetrized monthly $hat(Sigma)_t$ (eigenvalues floored at $10^(-10)$) and standalone volatilities $sigma_(i,t) = sqrt((hat(Sigma)_t)_(i i))$, the core optimization programs (baseline risk aversion $lambda = 5$) are:
$ w^"MVO"_t = arg max_(w in cal(W)_t) (w^T hat(mu)_t - lambda / 2 w^T hat(Sigma)_t w), quad w^"GMV"_t = arg min_(w in cal(W)_t) w^T hat(Sigma)_t w, $
$ w^"MaxDiv"_t = arg max_(w in cal(W)_t) (w^T sigma_t) / sqrt(w^T hat(Sigma)_t w), quad w^"RP"_t = arg min_(w in cal(W)_t) sum_(i=1)^(N_t) ((w_i (hat(Sigma)_t w)_i) / (w^T hat(Sigma)_t w) - 1 / N_t)^2. $
For *Black–Litterman*, equilibrium excess returns $Pi_t = lambda hat(Sigma)_t w_(M,t)$ use a uniform eligible prior $w_(M,t) = (1/N_t) bold(1)$ (market-cap prior in sensitivity). Absolute FM views ($P = I$) are converted to excess returns $Q_t = hat(mu)_t - r_(f,t) bold(1)$ with $tau = 0.05$ and $Omega_t = 2 tau "diag"(hat(Sigma)_t)$, producing posterior returns fed into MVO:
$ hat(mu)_("BL",t) = r_(f,t) bold(1) + Pi_t + tau hat(Sigma)_t (tau hat(Sigma)_t + Omega_t)^(-1) (Q_t - Pi_t). $
To internalize trading friction, we also test an L1 turnover-penalized MVO feeding marked post-trade stock weights $w^"ref"_t$ (as fractions of total NAV including cash) from Part 4 back into Part 3:
$ w^"MVO-pen"_t = arg min_(w in cal(W)_t) (-w^T hat(mu)_t + lambda / 2 w^T hat(Sigma)_t w + c sum_(i in cal(E)_t) |w_i - w^"ref"_(i,t)|), quad c = 0.001, $
linearized via auxiliary trade variables in SLSQP.

== Implementation, Input Interaction, and Sensitivity

Each allocator combines Part 1 and Part 2 inputs differently, which explains their sharp empirical divergence. MVO uses both $hat(mu)_t$ and $hat(Sigma)_t$ directly: under a full-investment constraint, subtracting $r_(f,t)$ shifts $w^T hat(mu)_t$ by a constant without changing weights, so optimal tilts scale directly with the precision-weighted signal $hat(Sigma)_t^(-1) hat(mu)_t$ subject to the 10% cap. Black–Litterman mediates between $hat(mu)_t$ and $hat(Sigma)_t$ by aligning excess views $Q_t = hat(mu)_t - r_(f,t) bold(1)$ with the equilibrium prior $Pi_t = lambda hat(Sigma)_t w_(M,t)$, shrinking aggressive cross-sectional bets where stock-specific variance $Omega_(i i,t)$ is large. By contrast, GMV, MaxDiv, and Risk Parity discard $hat(mu)_t$ completely and depend exclusively on $hat(Sigma)_t$: GMV favors low-beta, low-specific-variance names; MaxDiv rewards high standalone volatility $sigma_(i,t)$ relative to pairwise correlation; and Risk Parity equalizes total variance contributions across all eligible stocks.

All programs run via SciPy's SLSQP with analytic gradients (`ftol` $= 10^(-12)$, 2,000 max iterations) from a uniform feasible start (local optima for non-convex MaxDiv and RP). Sensitivity across $lambda in {2, 5, 10}$ and BL priors shows that lower $lambda = 2$ amplifies FM bets (MVO Sharpe #score(allocation.find(row => row.model == mvo and row.prior == "Uniform" and int(row.aversion) == 2).at("Sharpe ratio")), BL Uniform #score(allocation.find(row => row.model == bl and row.prior == "Uniform" and int(row.aversion) == 2).at("Sharpe ratio")), `10.1x` turnover), while $lambda = 10$ dampens MVO Sharpe to #score(allocation.find(row => row.model == mvo and row.prior == "Uniform" and int(row.aversion) == 10).at("Sharpe ratio")); uniform priors beat market-cap priors across all $lambda$ by preserving small/mid-cap alpha.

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

To remove same-close look-ahead bias, Part 4 separates month-end target formation from execution: targets freeze after month $t$'s close and simulate fills at month $t+1$'s first trading close (first fill: January 5, 2015). Calendar-month returns compound drifted prior holdings through execution and post-trade holdings to month-end. Missing quotes or `UNTRADABLE.pkl` flags freeze existing positions; new `BLACKLIST.pkl` flags block buys; unfilled purchases stay in 0%-yield cash; `300330.SZ`'s May 2023 delisting settles in cash outside market turnover; and all trades pay 10 bp per side solved nonlinearly via Brent's method. Strategies and 1/N share identical execution rules. Because monthly A-share returns exhibit heavy left tails, we report all five core metrics—Annualized Return, Volatility, Sharpe Ratio, Calmar Ratio, and Maximum Drawdown—alongside Historical 95% Expected Shortfall (ES, worst 5% monthly losses with fractional cutoff weighting; Acerbi & Tasche, 2002) and Worst Monthly Loss.

#text(8.6pt, grid-table(performance-headers, performance-widths, performance-rows))
#note[116 realized months (Jan 2015–Aug 2024), 50 A-shares, 10% target cap, next-session close fills, 10 bp/side. Calmar $= frac("Net CAGR", |"Max DD"|)$; ES 95% covers #num(float(manifest.months) * 0.05, digits: 1) worst-month probability mass.]

#v(4pt)
#grid(
  columns: (1fr, 1fr),
  gutter: 10pt,
  fig("wealth", width: 100%),
  fig("rolling_sharpe", width: 100%),
)
#note[Left: Net cumulative wealth of 1 unit (10 bp/side). Right: Rolling 24-month net Sharpe ratios across 2015–2024 market regimes.]
#v(4pt)

Formal inference against 1/N uses 4,000 paired six-month circular block-bootstrap draws (Ledoit & Wolf, 2008) and Newey–West HAC alpha $t$-statistics:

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
#text(8.8pt, grid-table(
  ("Strategy", "CAGR Gap", ..sharpe-headings, "Alpha t (HAC)", "Net Active Mean 95% CI"),
  (1.45fr, .82fr, ..sharpe-widths, .9fr, 1.45fr),
  sig,
))

== Critical Analysis: Drivers, Frictions, and Applicability

*Why MVO led yet lacked statistical significance.* MVO alone beat 1/N on CAGR (#pct(perf.at("Annualized return")) vs. #pct(ew.at("Annualized return"))), Sharpe (#score(perf.at("Sharpe ratio")) vs. #score(ew.at("Sharpe ratio"))), Calmar (#score(perf.at("Calmar ratio")) vs. #score(ew.at("Calmar ratio"))), and ES 95% (#pct(perf.at("Monthly historical ES 95%")) vs. #pct(ew.at("Monthly historical ES 95%"))). Exact return attribution explains the mechanism: MVO's gross active arithmetic mean of #pp(mv-gap.gross_gap)/yr stems from a strong forecast tilt of #pp(mv-gap.signal_annualized) ($t = 39.1$, mean weight-forecast correlation `0.496`), partially offset by #pp(mv-gap.timing_annualized) in timing/residual variance and a #num(float(mv-gap.incremental_cost_drag) * 100, digits: 2) pp incremental fee drag. Style regression confirms MVO captured Part 1's signals via negative liquidity (`-0.90`, $t = -4.16$), residual volatility (`-0.59`, $t = -2.23$), and size (`-0.74`, $t = -2.22$) loadings plus positive momentum (`+0.35`, $t = 2.19$). Yet concentrating into `13.0` effective names (`11.9%` tracking error) over 116 volatile months yields a Sharpe-gap 95% CI of #sharpe-ci(mvo-test, 6) (HAC alpha $t = 0.95$)—statistically unresolved.

*Why other allocators diverged.* Ignoring expected returns crippled GMV (#pct(gmv-row.at("Annualized return")), Sharpe #score(gmv-row.at("Sharpe ratio"))) and MaxDiv (#pct(maxdiv-row.at("Annualized return")), Max DD #pct(maxdiv-row.at("Maximum drawdown"))). Worse, MaxDiv's volatility-weighted numerator systematically overweighted high-idiosyncratic-vol names (`corr(w, mu) = -0.328`), creating a #pp(maxdiv-gap.signal_annualized) anti-signal drag and statistically significant underperformance (95% CI #sharpe-ci(maxdiv-test, 6), alpha $t = -2.40$). Risk Parity hugged 1/N (`0.79%` tracking error, `47.6` effective names, `1.01x` turnover) because Model B assigns #pct(mv-risk.factor_variance_share) of MVO's variance (`97.7%` of 1/N's) to shared factors, equalizing marginal risk contributions. Black–Litterman achieved the lowest volatility (#pct(bl-row.at("Annualized volatility"))) and shallowest Max DD (#pct(bl-row.at("Maximum drawdown")), Calmar #score(bl-row.at("Calmar ratio"))) at half MVO's turnover (`4.15x`), but $tau = 0.05$ shrank FM tilts (`+2.69 pp`) too far to clear costs.

*Regimes, transaction costs, and turnover control.* Subperiod performance is regime-dependent: MVO beat 1/N strongly in the 2015 boom-crash (`+184.4%` vs. `+167.7%`) and 2021–2022 drawdown (`+25.3%` vs. `+10.7%`; Sharpe `0.849` vs. `0.441`), but lagged during 2018 deleveraging (`-38.1%` vs. `-34.9%`) and the 2023–2024 small-cap/quant squeeze (`-18.4%` vs. `-9.0%`). Costs are equally decisive:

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
MVO's edge survives 30 bp (`0.354` vs. `0.320` Sharpe) but vanishes by 50 bp (`0.310` vs. `0.313`). Adding the L1 turnover penalty ($c = 0.001$) trims MVO turnover `7.89x → 6.16x` (`7.63% → 5.95%` cumulative fees) while lifting net CAGR (`10.67% → 10.69%`), Sharpe (`0.398 → 0.401`), Calmar (`0.205 → 0.212`), Max DD (`-52.0% → -50.4%`), and ES 95% (`19.67% → 19.40%`).

*Strengths, weaknesses, and real-world applicability.* A-share suspensions froze holdings in #mv-exec.MonthsWithFrozenHoldings months for MVO (#ew-exec.MonthsWithFrozenHoldings for 1/N), reaching #pct(mv-exec.MaxFrozenWeight) frozen weight in 2015 and drifting executed weights up to #pct(mv-exec.MaxExecutedWeight). Key strengths include reproducible manifests (`SHA-256` hashes, 109 passing tests), causal delayed fills, and fat-tail inference. Four limitations remain: (i) missing vendor release and restatement timestamps; (ii) absent industry labels preventing sector attribution; (iii) unmodeled short-term volatility clustering in Model B; and (iv) shared 116-month evaluation and extension-selection windows.

= 6. Conclusion

By grounding every module in explicit financial market assumptions—cross-sectional rank-FM return forecasting (Part 1), 800-stock Barra-style covariance modeling (Part 2), five constrained allocators (Part 3), and causal delayed-close fat-tail evaluation (Part 4)—this project clarifies where statistical modeling adds value and where markets impose hard limits.

Four lessons stand out for statistical modeling in financial markets. First, *cross-sectional regularization dominates individual extrapolation*: rank-standardized, FDR-screened FM ridge (`+0.127` IC) drives MVO's advantage, whereas historical means (`-0.065` IC) destroy value, and pre-registered gating prevented adopting noisy lagged accounting fields. Second, *allocator assumptions must match signal quality*: MVO converted ranking skill into `+3.0 pp`/yr CAGR and `+0.054` Calmar over 1/N, while return-blind MaxDiv implicitly bet against our signal (`-3.1%` CAGR, `-74.2%` Max DD). Third, *microstructure frictions and tail risk are first-order*: delayed execution, suspension freezes, 50 bp impact costs, and `-31%` worst-month shocks require explicit L1 turnover penalties and Expected Shortfall monitoring. Fourth, *1/N remains an unforgiving statistical benchmark* over finite samples; modest Sharpe gains carry wide block-bootstrap uncertainty. Future work should incorporate point-in-time industry classifications, dynamic GARCH factor volatilities to address residual volatility clustering, and a strictly separated post-selection holdout period.
