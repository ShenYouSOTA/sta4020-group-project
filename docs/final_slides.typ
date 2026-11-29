#import "final_tables.typ": *

#set document(
  title: "Forecasting and Allocating Across 50 China A-Shares",
  author: "Junhan Fu, Jingyue Wang, Ming Gao",
)
#set page(
  width: 16in,
  height: 9in,
  margin: (x: 0.72in, top: 0.48in, bottom: 0.56in),
  footer: context grid(
    columns: (1fr, auto),
    align(left, text(12pt, fill: rgb("#6c7e8a"))[STA4020 Final Presentation · Fall 2026 · 50 China A-Shares (2015–2024)]),
    align(right, text(12pt, fill: rgb("#526471"), weight: "bold")[#counter(page).display("1 / 1", both: true)]),
  ),
)
#set text(font: "Liberation Sans", size: 19pt, fill: rgb("#162e3a"), lang: "en")
#set par(leading: 0.62em, spacing: 0.65em)

#let navy = rgb("#17465a")
#let teal = rgb("#1e6f7a")
#let muted = rgb("#526471")
#let card-bg = rgb("#f4f8fa")
#let card-border = rgb("#cfe0e8")
#let accent-bg = rgb("#e7f2f5")

#let section-tag(body) = text(13pt, fill: teal, weight: "bold", tracking: 0.06em, upper(body))
#let slide-title(tag, body) = {
  block(above: 0pt, below: 6pt, section-tag(tag))
  block(above: 0pt, below: 18pt, text(32pt, fill: navy, weight: "bold", body))
}
#let small(body) = text(14.5pt, fill: muted, body)
#let card(title, body, fill: card-bg) = box(
  width: 100%,
  inset: (x: 16pt, y: 14pt),
  radius: 6pt,
  fill: fill,
  stroke: 0.75pt + card-border,
  [
    #text(18pt, fill: navy, weight: "bold", title)
    #v(6pt)
    #text(16pt, body)
  ],
)
#let kpi(value, label-text, sub-text) = box(
  width: 100%,
  inset: (x: 18pt, y: 16pt),
  radius: 6pt,
  fill: card-bg,
  stroke: (left: 4pt + navy, rest: 0.6pt + card-border),
  [
    #text(34pt, fill: navy, weight: "bold", value)
    #v(3pt)
    #text(16pt, fill: rgb("#162e3a"), weight: "bold", label-text)
    #v(2pt)
    #text(13.5pt, fill: muted, sub-text)
  ],
)

#let perf = model-row(mvo)
#let ew = model-row(benchmark)
#let bl-row = model-row(bl)
#let maxdiv-row = model-row(maxdiv)
#let rp-row = model-row(rp)
#let compare = records("versus_benchmark")
#let mvo-test = find(compare, "", mvo)
#let maxdiv-test = find(compare, "", maxdiv)
#let rp-test = find(compare, "", rp)
#let gaps = records("return_attribution")
#let mv-gap = find(gaps, "model", mvo)
#let maxdiv-gap = find(gaps, "model", maxdiv)
#let risk-split = find(records("risk_decomposition"), "model", mvo)
#let execution = records("execution")
#let mv-exec = find(execution, "Model", mvo)
#let ew-exec = find(execution, "Model", benchmark)
#let costs = records("cost_sensitivity")
#let alloc = records("portfolio_sensitivity")
#let turnover-meta = manifest.at("mvo_turnover_experiment", default: (:))
#let turnover-metrics = records-at(final-dir + turnover-meta.output + "/performance_summary.csv")
#let mv-pen = turnover-metrics.find(row => row.Model != mvo)

// ============================================================================
// SLIDE 1: TITLE & EXECUTIVE HEADLINE
// ============================================================================
#v(0.28in)
#section-tag[STA4020 · Statistical Modeling in Financial Markets · Fall 2026]
#v(14pt)
#text(46pt, weight: "bold", fill: navy)[Forecasting and Allocating #linebreak() Across 50 China A-Shares]
#v(10pt)
#text(21pt, fill: muted)[End-to-End Expected Return, Barra-Style Risk, Constrained Allocation & Fat-Tail Evaluation #linebreak() Out-of-Sample Monthly Backtest · January 2015 – August 2024]
#v(12pt)
#text(18pt, fill: navy, weight: "bold")[#group-members]

#v(0.32in)
#grid(
  columns: (1fr, 1fr, 1fr, 1fr),
  gutter: 18pt,
  kpi(str(manifest.months) + " mos", "Out-of-Sample Window", "50 fixed A-shares · 10 bp/side"),
  kpi(pct(perf.at("Annualized return")), "MVO Net CAGR", "vs. " + pct(ew.at("Annualized return")) + " for 1/N benchmark"),
  kpi(score(perf.at("Sharpe ratio")), "MVO Sharpe Ratio", "vs. " + score(ew.at("Sharpe ratio")) + " for 1/N (CI spans 0)"),
  kpi(score(perf.at("Calmar ratio")), "MVO Calmar Ratio", "vs. " + score(ew.at("Calmar ratio")) + " for 1/N"),
)

#v(0.42in)
#small[Reproducible pipeline (`manifest.json`, tag #raw(manifest.tag)) · Causal next-session close fills · Paired block-bootstrap & Expected Shortfall inference]

// ============================================================================
// SLIDE 2: METHODOLOGY OVERVIEW & FINANCIAL MARKET ASSUMPTIONS
// ============================================================================
#pagebreak()
#slide-title("1. Methodology · Architecture & Core Assumptions", "Every pipeline stage encodes an explicit market assumption")

#grid(
  columns: (1fr, 1fr),
  gutter: 18pt,
  row-gutter: 16pt,
  card(
    "Part 1 · Expected Return Model",
    [
      *Assumption:* A-share alpha is cross-sectional, time-varying, and heavy-tailed; individual historical means mean-revert. \
      *Decision:* 72m rolling Fama–MacBeth ridge ($alpha = 0.10$) on mid-rank standardized features with 6m block-bootstrap IC + BY FDR ($q <= 0.10$).
    ],
  ),
  card(
    "Part 2 · Covariance Model",
    [
      *Assumption:* Stock co-movement obeys a low-rank systematic factor structure priced across the broad market with heteroskedastic cap noise. \
      *Decision:* Barra-style Model B (800 largest liquid A-shares, 8 styles, $sqrt("mcap")$ WLS from 2005) + frozen delisting variance for `300330.SZ`.
    ],
  ),
  card(
    "Part 3 · Portfolio Construction",
    [
      *Assumption:* Allocators reflect belief in signal accuracy vs. risk stability under China A-share long-only and concentration limits. \
      *Decision:* Five SLSQP allocators (MVO, BL, GMV, MaxDiv, RP) with 10% cap, vendor tradability mask, plus L1 turnover penalty ($c = 0.001$).
    ],
  ),
  card(
    "Part 4 · Execution & Fat-Tail Evaluation",
    [
      *Assumption:* Month-end inputs cannot trade at the same close; A-share returns exhibit suspensions, price limits, and fat left tails. \
      *Decision:* Next-month first-session close fills, 10 bp/side cash-funded fees, Historical 95% ES, and paired circular block-bootstrap Sharpe CIs.
    ],
  ),
)

#v(14pt)
#box(
  width: 100%,
  inset: (x: 16pt, y: 10pt),
  radius: 5pt,
  fill: accent-bg,
  text(16pt, fill: navy)[*Universe & Preprocessing:* Fixed 50-stock universe locked Dec 30, 2014 (labels through Nov 2014; retains later delisted `300330.SZ`). Month-end vendor `BLACKLIST` & `UNTRADABLE` masks align across all strategies and 1/N.],
)

// ============================================================================
// SLIDE 3: METHODOLOGY (PART 1) — EXPECTED RETURN MODEL
// ============================================================================
#pagebreak()
#slide-title("1. Methodology · Part 1: Expected Return Model", "IC-screened Fama–MacBeth ridge dominates static means")

#grid(
  columns: (0.95fr, 1.25fr),
  gutter: 28pt,
  align: top,
  [
    #card(
      "Preprocessing & Signal Design",
      [
        - *11 market candidates* at penultimate trading close (size, 21d value, 63d/12w vol, 8w/12–1m/MTD/5d/1m returns, PCA-1 loading, PCA residual vol).
        - *Outlier control:* Mid-rank standardization $z = sqrt(12)(u - 0.5)$ and 1%/99% target return winsorization.
        - *Multiple-testing screen:* 72m rolling Rank IC, 6m block resampling, BY FDR $q <= 0.10$ (5–9 factors pass monthly).
        - *Pre-registered test:* Added 6 accounting descriptors lagged 1 calendar month; rejected under pre-specified gate.
      ],
    )
  ],
  [
    #text(16pt, grid-table(
      ("Forecast", "Rank IC", "ICIR", "MVO CAGR", "Sharpe", "Calmar"),
      (1.55fr, .8fr, .75fr, .95fr, .8fr, .8fr),
      (
        ("historical", "72m Hist. Mean"),
        ("fm", "11-Factor FM Ridge"),
        ("extended", "FM + 6 Lagged Acct."),
      ).map(pair => {
        let row = find(ret, "", pair.at(0))
        let oos = records("forecast_portfolios").find(r => r.forecast == pair.at(0) and r.model == mvo)
        (pair.at(1), score(row.mean_rank_ic), score(row.icir),
         pct(oos.at("Annualized return")), score(oos.at("Sharpe ratio")), score(oos.at("Calmar ratio")))
      }),
    ))
    #v(14pt)
    #card(
      "Key Modeling Justifications",
      [
        - *vs. Historical Mean:* Trailing asset averages suffer negative Rank IC (`-0.065`) and negative MVO CAGR (`-1.7%`). FM ridge lifts Rank IC to `+0.127` (ICIR `0.645`).
        - *vs. Lagged Accounting:* IC gain #num(selection.ic_gain, digits: 4) (95% CI [#num(selection.ic_gain_ci95.at(0), digits: 4), #num(selection.ic_gain_ci95.at(1), digits: 4)]) did not clear zero and trimmed MVO Sharpe (`0.398 → 0.391`).
        - *vs. Regression Trees:* Auxiliary tree comparison showed similar returns with lower Rank IC; linear FM retained for parsimony.
      ],
      fill: accent-bg,
    )
  ],
)

// ============================================================================
// SLIDE 4: METHODOLOGY (PART 2) — COVARIANCE MODEL
// ============================================================================
#pagebreak()
#slide-title("1. Methodology · Part 2: Covariance Model", "Broad-universe Barra Model B solves conditioning & history limits")

#text(16.5pt, grid-table(
  ("Risk Estimator", "PD Months", "Pred. 1/N Vol.", "Gross 1/N Vol.", "QLIKE", "MZ Joint p", "Bias p", "Q(6) p"),
  (1.2fr, .9fr, 1.05fr, 1.05fr, .8fr, .9fr, .8fr, .8fr),
  risk-rows,
))
#v(6pt)
#small[All four covariance estimators are calibrated on the identical executed 1/N portfolio path over 116 months. Lower QLIKE is better.]

#v(16pt)
#grid(
  columns: (1fr, 1fr, 1fr),
  gutter: 18pt,
  card(
    "800-Stock Broad WLS",
    [
      Estimates Market + 8 styles (Size, Value, Mom, Rev, ResVol, Liq, Quality, Lev) on the 800 largest liquid A-shares from 2005 (`119` initial months vs. `23` in Model A), weighted by $sqrt("mcap")$.
    ],
  ),
  card(
    "Conditioning & Delisting Guard",
    [
      $hat(Sigma)_t = X_t hat(F)_t X_t^T + "diag"(hat(s)_t^2)$ is strictly PD at *116/116* origins (Sample fails 27 times; max style VIF `3.36`). Freezes `300330.SZ` specific variance from May 2023.
    ],
  ),
  card(
    "Honest Calibration Critique",
    [
      No vendor industry labels (single market intercept). Expanding factor covariance is conservative (`42.0%` vs. `34.3%` realized) and leaves volatility clustering ($Q(6)$ $p < 0.001$).
    ],
  ),
)

// ============================================================================
// SLIDE 5: METHODOLOGY (PART 3) — PORTFOLIO CONSTRUCTION & CONSTRAINTS
// ============================================================================
#pagebreak()
#slide-title("1. Methodology · Part 3: Portfolio Construction", "Five constrained allocators test signal conviction vs. risk control")

#grid(
  columns: (1.15fr, 1fr),
  gutter: 28pt,
  align: top,
  [
    #card(
      "Allocators & Constraints (SLSQP, Eigenvalue Floor 10⁻¹⁰)",
      [
        - *MVO ($lambda = 5$):* $max w^T hat(mu)_t - (lambda/2) w^T hat(Sigma)_t w$ — trusts FM forecasts.
        - *Black–Litterman:* Shrinks FM views ($tau = 0.05$, $Omega = 2tau"diag"(hat(Sigma))$) toward uniform equilibrium prior $Pi = lambda hat(Sigma) w_M$.
        - *GMV / MaxDiv / Risk Parity:* Ignore $hat(mu)_t$; rely solely on $hat(Sigma)_t$.
        - *A-Share Constraints:* Long-only ($w_i >= 0$), fully invested ($sum w_i = 1$), *10% single-name cap*, month-end tradability/blacklist screen.
        - *Delayed Execution:* Targets frozen at month-end `t`; fills simulated at *month `t+1` first trading close* (10 bp/side).
      ],
    )
  ],
  [
    #text(17pt, fill: navy, weight: "bold")[Risk-Aversion & BL Prior Sensitivity]
    #v(8pt)
    #let sensitivity = (2, 5, 10).map(a => {
      let mv = alloc.find(r => r.model == mvo and int(r.aversion) == a and r.prior == "Uniform")
      let blu = alloc.find(r => r.model == bl and int(r.aversion) == a and r.prior == "Uniform")
      let blc = alloc.find(r => r.model == bl and int(r.aversion) == a and r.prior == "Market cap")
      (str(a), pct(mv.at("Annualized return")), score(mv.at("Sharpe ratio")),
       score(blu.at("Sharpe ratio")), score(blc.at("Sharpe ratio")))
    })
    #text(16pt, grid-table(
      ("λ", "MVO CAGR", "MVO Sharpe", "BL Uniform", "BL Cap"),
      (.55fr, 1.0fr, 1.05fr, 1.05fr, .95fr),
      sensitivity,
    ))
    #v(14pt)
    #card(
      "Parameter Insight",
      [
        Lower $lambda = 2$ scales FM exposure (MVO Sharpe `0.562`, BL `0.438`) but raises turnover to `10.1x`. Uniform BL beats market-cap prior across all $lambda$ by preserving small/mid-cap alpha.
      ],
      fill: accent-bg,
    )
  ],
)

// ============================================================================
// SLIDE 6: EMPIRICAL RESULTS — PERFORMANCE VS 1/N BENCHMARK
// ============================================================================
#pagebreak()
#slide-title("2. Empirical Results · Out-of-Sample Performance", "MVO leads on return, Sharpe, Calmar & ES — but CI spans zero")

#grid(
  columns: (1.18fr, 0.95fr),
  gutter: 24pt,
  align: horizon,
  [
    #text(15.2pt, grid-table(
      ("Strategy", "CAGR", "Vol.", "Sharpe", "Calmar", "Max DD", "ES 95%"),
      (1.35fr, .82fr, .76fr, .82fr, .82fr, .88fr, .82fr),
      slide-performance-rows,
    ))
    #v(10pt)
    #small[116 realized months (Jan 2015 – Aug 2024), next-session close fills, 10 bp/side. Historical ES 95% averages the worst 5% of monthly net losses.]
  ],
  image(final-dir + "figures/wealth.png", width: 100%),
)

#v(14pt)
#grid(
  columns: (1fr, 1fr),
  gutter: 18pt,
  card(
    "Benchmark Inference (Paired 6m Block Bootstrap)",
    [
      MVO Sharpe gap vs. 1/N = *`+0.072`*, 95% CI *#sharpe-ci(mvo-test, 6)* (HAC alpha $t = #score(mvo-test.at("Alpha t-statistic"))$). Pointwise return lead is economically meaningful (`+3.0 pp`/yr) yet statistically unresolved.
    ],
    fill: accent-bg,
  ),
  card(
    "Cross-Strategy Takeaways",
    [
      *Black–Litterman* achieves lowest volatility (`33.9%`) and shallowest Max DD (`-47.6%`, Calmar `0.154`). *MaxDiv* significantly underperforms 1/N (Sharpe 95% CI #sharpe-ci(maxdiv-test, 6)).
    ],
  ),
)

// ============================================================================
// SLIDE 7: EMPIRICAL RESULTS — REGIME DYNAMICS & TAIL RISK
// ============================================================================
#pagebreak()
#slide-title("2. Empirical Results · Patterns, Regimes & Market Frictions", "Performance varies sharply across A-share market cycles")

#grid(
  columns: (1.1fr, 1fr),
  gutter: 24pt,
  align: top,
  [
    #image(final-dir + "figures/rolling_sharpe.png", width: 100%)
    #v(6pt)
    #small[Rolling 24-month net Sharpe ratios across the five strategies and eligible 1/N benchmark.]
  ],
  [
    #card(
      "Subperiod Regime Patterns (MVO vs. 1/N)",
      [
        - *2015 Boom/Crash:* MVO `+184.4%` vs. 1/N `+167.7%`; heavy suspension freezes (`68.5%`–`75.3%` peak frozen weight).
        - *2018 De-Risking:* Both hit hard (`-38.1%` vs. `-34.9%`).
        - *2021–2022 Drawdown:* MVO strongest relative window (`+25.3%` vs. `+10.7%`; Sharpe `0.849` vs. `0.441`).
        - *2023–2024 Slump:* Small-cap/quant liquidity squeeze hurt MVO (`-18.4%` vs. `-9.0%`).
      ],
    )
    #v(12pt)
    #card(
      "Fat Tails & Operational Challenges",
      [
        - Worst single-month loss reaches *30.8%* (MVO) to *31.9%* (1/N); Monthly ES 95% sits near *20%*.
        - Frozen holdings occurred in *#mv-exec.MonthsWithFrozenHoldings* months for MVO (*#ew-exec.MonthsWithFrozenHoldings* for 1/N), causing drifted weights up to *#pct(mv-exec.MaxExecutedWeight)* above the 10% target cap.
      ],
      fill: accent-bg,
    )
  ],
)

// ============================================================================
// SLIDE 8: CRITICAL ANALYSIS — ATTRIBUTION, COSTS & TURNOVER
// ============================================================================
#pagebreak()
#slide-title("2. Empirical Results · Critical Analysis", "Signal tilt drives MVO; high turnover makes costs decisive")

#grid(
  columns: (1.05fr, 1fr),
  gutter: 26pt,
  align: top,
  [
    #card(
      "Return & Risk Attribution (Parts 1–3 → Part 4)",
      [
        - *MVO Return Split:* Gross active mean *#pp(mv-gap.gross_gap)/yr* = *#pp(mv-gap.signal_annualized)* forecast tilt ($t = 39.1$) + *#pp(mv-gap.timing_annualized)* timing/residual; extra fees subtract *#num(float(mv-gap.incremental_cost_drag) * 100, digits: 2) pp*.
        - *Style Drivers:* MVO loaded negatively on liquidity (`-0.90`), residual vol (`-0.59`), and size (`-0.74`), plus positive momentum (`+0.35`).
        - *Risk Split:* Common factors explain *#pct(risk-split.factor_variance_share)* of MVO variance (`97.7%` for 1/N) → explains why Risk Parity tracks 1/N (`0.79%` TE).
        - *Why MaxDiv Failed:* Overweighted high-idiosyncratic-vol names → *#pp(maxdiv-gap.signal_annualized)* negative forecast tilt.
      ],
    )
  ],
  [
    #text(17pt, fill: navy, weight: "bold")[Transaction Cost Sweep (One-Way)]
    #v(6pt)
    #let cost-rows = ("0.0", "10.0", "30.0", "50.0").map(c => {
      let mv = costs.find(r => r.cost_bps == c and r.Model == mvo)
      let base = costs.find(r => r.cost_bps == c and r.Model == benchmark)
      (c + " bp", pct(mv.annualized_return), score(mv.sharpe_ratio), score(base.sharpe_ratio))
    })
    #text(16pt, grid-table(
      ("Cost", "MVO CAGR", "MVO Sharpe", "1/N Sharpe"),
      (.9fr, 1.05fr, 1.1fr, 1.05fr),
      cost-rows,
    ))
    #v(14pt)
    #card(
      "L1 Turnover Penalty Fix (c = 0.001)",
      [
        Feeding marked holdings back into Part 3 cuts MVO turnover *7.89x → 6.16x* (`-22%`) and trims cumulative cost `7.63% → 5.95%`: \
        - Net Sharpe: *0.398 → 0.401* · Calmar: *0.205 → 0.212* \
        - Monthly ES 95%: *19.67% → 19.40%* · Max DD: *-52.0% → -50.4%*
      ],
      fill: accent-bg,
    )
  ],
)

// ============================================================================
// SLIDE 9: CONCLUSION & IMPLICATIONS
// ============================================================================
#pagebreak()
#slide-title("3. Conclusion · Takeaways & Lessons Learned", "What this study implies for statistical modeling in finance")

#grid(
  columns: (1fr, 1fr),
  gutter: 18pt,
  row-gutter: 16pt,
  card(
    "1. Cross-Sectional Regularization Beats Extrapolation",
    [
      Rank-standardized, FDR-screened Fama–MacBeth ridge (`+0.127` IC) decisively beats stock-level historical means (`-0.065` IC). Pre-registered gating prevented adding noisy lagged accounting fields.
    ],
  ),
  card(
    "2. Align Allocator Assumptions With Signal Quality",
    [
      MVO converted Part 1's ranking skill into `+3.0 pp`/yr CAGR and `+0.054` Calmar over 1/N. Ignoring returns in MaxDiv created structural anti-signal bets (`-3.1%` CAGR, `-74.2%` Max DD).
    ],
  ),
  card(
    "3. Execution Frictions & Fat Tails Are First-Order",
    [
      Same-close backtests hide look-ahead; A-share halts freeze positions for up to half the sample; 50 bp impact wipes out unpenalized MVO. L1 turnover penalties and ES 95% bridge theory and practice.
    ],
  ),
  card(
    "4. Statistical Humility & Future Improvements",
    [
      Even `+3.0 pp`/yr over 116 months sits inside wide block-bootstrap CIs — 1/N remains a tough bar. Next steps: point-in-time sector labels, GARCH factor volatilities, and a strict post-selection holdout.
    ],
    fill: accent-bg,
  ),
)

// ============================================================================
// SLIDE 10: Q&A & TEAM RESPONSIBILITIES
// ============================================================================
#pagebreak()
#slide-title("4. Q&A · Questions & Discussion", "Thank you — ready for questions on models, audit & results")

#grid(
  columns: (1fr, 1fr),
  gutter: 24pt,
  align: top,
  [
    #card(
      "Topics Ready for Deep-Dive Q&A",
      [
        - *Look-Ahead & Execution Audit:* Separating Dec 31 decisions from Jan 5 close fills; handling missing quotes & `300330.SZ` delisting.
        - *Part 1 Model Selection:* Why lagged accounting descriptors and regression trees did not replace 11-factor FM ridge.
        - *Part 2 Covariance Trade-Offs:* Why Model B beats Sample on conditioning/history despite conservative vol & $Q(6)$ clustering.
        - *Non-Normal Inference:* Circular block-bootstrap Sharpe CIs (3m/6m/12m) vs. Gaussian Memmel tests & ES 95%.
      ],
      fill: accent-bg,
    )
  ],
  [
    #text(18pt, fill: navy, weight: "bold")[Group Section Ownership]
    #v(8pt)
    #text(14.5pt, text-table(
      ("Part", "Author (ID)", "Primary Focus"),
      (.6fr, 1.35fr, 1.95fr),
      (
        ("Part 1", "Junhan Fu (123090114)", "Feature pipeline, IC/BY screen, FM & trees"),
        ("Part 2", "Jingyue Wang (123020252)", "800-stock Barra Model B & risk calibration"),
        ("Part 3", "Ming Gao (123090123)", "Five SLSQP allocators, BL & L1 turnover"),
        ("Part 4", "Joint (All Members)", "Delayed-close backtest, ES, bootstrap & audit"),
      ),
    ))
    #v(14pt)
    #small[Full code, 109 passing unit/architecture tests, and reproducible `manifest.json` included in repository submission.]
  ],
)
