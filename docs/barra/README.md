# Barra risk forecasts and portfolio results

**Broad Barra reduced full-period variance forecast loss for all five optimized portfolios in both runs.** Net returns rose for four strategies with Fama–MacBeth (FM) and three with regression trees. Both mean–variance portfolios had deeper drawdowns.

## What changed

Both the broad model (B) and the 50-stock model (A) previously used sample factor covariance and historical residual variances. They now use the [upstream defaults](https://github.com/JYWang05/barra-style-risk-model/commit/fc03f131b3f4b7229c70cdb2fd756222dcaf6622).

1. Keep the existing lagged, constrained factor regressions. Estimate factor correlations from the eigenfactor-adjusted covariance.
2. Fit a separate Student-t GARCH(1,1) to each active factor and stock residual. The ARCH/GARCH fix bounds the intercept and the Student-t degrees of freedom to prevent extreme short-history fits.
3. Rescale factor correlations with next-month factor volatilities. Map the result through current exposures and add forecast stock-specific variances. The constrained industry has zero return. Exited stocks keep their last pre-exit specific forecast and zero factor exposure.

This comparison changes the risk estimator and the numerical bounds together. It cannot isolate the effect of the Student-t fix alone.

## Portfolio outcomes

January 2015–August 2024, 116 months per run. Each pool has 50 stocks, with 13 in common. Decisions use a 10% target cap, next-session close fills and 10 bp per side. Arrows compare previous and updated values within each pool. CAGR is net compound annual growth.

| Strategy | FM CAGR | FM Sharpe | Tree CAGR | Tree Sharpe |
|---|---:|---:|---:|---:|
| Mean–variance (MVO) | 10.99% → 13.01% | 0.406 → 0.461 | 14.89% → 15.53% | 0.507 → 0.527 |
| Black–Litterman | 7.67% → 7.36% | 0.325 → 0.316 | 8.11% → 7.53% | 0.335 → 0.319 |
| Minimum variance | 3.76% → 6.53% | 0.218 → 0.294 | 1.46% → 3.28% | 0.133 → 0.188 |
| Maximum diversification | −2.81% → −0.96% | 0.049 → 0.105 | −4.05% → −4.43% | −0.021 → −0.017 |
| Risk parity | 7.53% → 7.98% | 0.322 → 0.334 | 5.92% → 6.24% | 0.273 → 0.282 |
| Eligible equal weight (1/N) | 7.88% → 7.88% | 0.331 → 0.331 | 6.08% → 6.08% | 0.278 → 0.278 |

MVO's Sharpe advantage over 1/N was 0.130 for FM and 0.249 for trees. Six-month block-bootstrap 95% intervals were [−0.057, 0.343] and [0.045, 0.470]. The tree pool uses five retrospective exit dates. Both analyses reuse a historical evaluation window.

## Forecast accuracy

For each portfolio and month, all estimators score the same target weights against the same next-month squared excess return. Lower QLIKE means lower forecast loss. The benchmark's realized volatility below uses these targets, before execution costs and delays.

| 1/N | Previous B volatility | New B volatility | Realized volatility | B QLIKE | A QLIKE | Sample QLIKE | Ledoit–Wolf QLIKE |
|---|---:|---:|---:|---:|---:|---:|---:|
| FM | 42.30% | 36.37% | 35.60% | −3.791 | −3.739 | −3.514 | −3.468 |
| Tree | 42.46% | 36.41% | 34.55% | −3.867 | −3.466 | −3.600 | −3.535 |

The full-period lead weakened in the last 58 months. Broad Barra led on one of five FM portfolios and three of five tree portfolios. When each estimator chose its own FM MVO weights, Ledoit–Wolf earned 17.07% net CAGR versus 13.01% for broad Barra. The tree branch compares all four risk forecasts but optimizes only with broad Barra.

## What to update before publishing the group documents

Use the FM run for the main deliverables. Keep the tree results separate.

| Location | Revision |
|---|---|
| [English README](../../README.md) and [Chinese README](../../README.zh-CN.md) | Refresh all six rows, the wealth chart and the Part 2–4 assumptions. FM MVO now has 35.28% volatility, −55.38% maximum drawdown and 18.99% monthly expected shortfall at 95%. Use the revised Sharpe interval above. |
| [Experiment design §2](../FINAL_EXPERIMENT_DESIGN.md) and [report §3](../final_report.typ) | Replace the two historical variance estimates with the three steps above. Keep the positive-definite counts of 116 for B and 89 for Sample. Replace “similar QLIKE” with the matched values. |
| Report §§3 and 6, [slides 4 and 10](../final_slides.typ) | The 1/N Ljung–Box test for B gives p = 0.057. Remove the claim that every estimator shows clustering at p < 0.001. The joint calibration test still rejects B for 1/N (p = 0.0067). At 5% it rejects maximum diversification and risk parity among optimized FM portfolios, but no longer rejects MVO, Black–Litterman or minimum variance. |
| Report §§1–2 and 4–5, slides 1–3 and 5–8, [speaker script](../PART3_PART4_PRESENTATION_SCRIPT.md) | Refresh the holdout, sensitivity, performance, attribution and cost figures. FM remained selected and its 60-month holdout Sharpe was 0.437. A 0.001 penalty cut annual MVO turnover from 8.22× to 6.49× and lowered net CAGR from 13.01% to 12.26%. |
| Report §6 and slide 9 | The FM top 25 and MVO were nearly tied on Sharpe (0.460 vs 0.461). The top 20 reached 0.543. Both paired intervals against MVO include zero. Remove dynamic volatility forecasting from future work. |
| [Typst tables](../final_tables.typ), PDFs and previews | After revising the prose, compile both Typst sources with the same fresh FM tag using `--input tag=final-barra-replay`. Replace the report, slides, preview images and wealth curve together. Check the separately linked group deck for the same old figures. |

## Evidence and reproduction

[Performance by experiment](performance.csv) · [Calibration tests](risk_calibration.csv) · [Matched QLIKE by period](matched_qlike.csv) · [Benchmark comparisons](versus_benchmark.csv) · [Ranking comparisons](rank_baseline_comparisons.csv) · [Cost sensitivity](cost_sensitivity.csv) · [Turnover penalty](turnover.csv) · [Risk attribution](risk_decomposition.csv) · [Return attribution](return_attribution.csv)

The CSVs retain the report values with run and, where needed, case labels. In `performance.csv`, `default` is the primary run. FM `risk-b` reuses the same targets. The allocation cases vary risk aversion and prior. The matched QLIKE table also scores the previous broad covariance on the new targets.

- **FM** · Base `515503e`. Compare `final-control` with `final-verified`. Both use the same timestamp and log-amount precision fixes. The reproduced expected returns match the supplied forecasts within 2.1 × 10⁻¹⁷.
- **Tree** · Base `1834e5d`. Compare the published `tree` snapshot with `tree-default-run`. The tree branch has its own runner and exit rules.

With the [course files](../../data/README.md) in place, use a fresh tag. Both runs used Python 3.12.10 and one BLAS thread. FM used the project lock (SciPy 1.18.1). The tree run used its documented package pins (SciPy 1.15.1). Other SciPy versions failed to converge on individual series in testing. No estimator was substituted.

```sh
OPENBLAS_NUM_THREADS=1 uv run --locked --extra risk --extra final sta4020-run-final \
  --tag final-barra-replay --mvo-turnover-penalty 0.001
```

For the tree comparison, use a separate clean clone containing this PR and the [tree branch](https://github.com/ShenYouSOTA/sta4020-group-project/blob/1834e5d60e9b8412608e093eb36d3468da06a7c5/docs/TREE_EXPERIMENT.md). Start on this PR's head. Apply only the shared estimator changes and the [tree runner patch](tree.patch). Then run the pinned environment and replay command in `docs/TREE_EXPERIMENT.md`.

```sh
pr=$(git rev-parse HEAD)
git switch --detach 1834e5d
git diff 515503e "$pr" -- part2_risk_model tests/test_risk.py \
  src/sta4020_project/part2/broad_risk.py src/sta4020_project/part2/risk.py \
  src/sta4020_project/part2/styles.py | git apply -3
git show "$pr":docs/barra/tree.patch | git apply
```

The local runs distributed independent forecast dates across workers. A second replay from the saved covariances matched all 710 standard allocation and evaluation CSVs and six charts byte for byte. The 18 generated reports differed only in the weights path. This verifies downstream use of the matrices with the project's own optimizer and backtester.
