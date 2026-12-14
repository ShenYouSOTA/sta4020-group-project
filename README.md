# STA4020 · Regression tree stock selection and portfolio performance

**English** · [简体中文](README.zh-CN.md) · [Fama–MacBeth on main](https://github.com/ShenYouSOTA/sta4020-group-project/tree/main)

Regression trees select 50 A-shares and forecast returns each month for that same pool. Over 116 months from January 2015 to August 2024, mean–variance optimization earned **14.89%** a year after fees, compared with **6.08%** for equal weights. The Sharpe difference was 0.229. Its 95% interval of [−0.012, 0.474] from six-month blocks includes zero.

[19-slide presentation](docs/deliverables/Final_Slides.pdf) · [Run code](src/sta4020_project/pipeline/final.py) · [Reproduction guide](docs/TREE_EXPERIMENT.md) · [All results](part4_evaluation/reports/tree/tables/)

## From forecasts to realised returns

| Part | Method | Outputs |
| --- | --- | --- |
| [1 · Expected returns](part1_return_model/README.md) | Trees select a fixed pool in December 2014. Monthly training uses a rolling 72-month window. The linear model serves as a Part 1 comparison. | [Pool](artifacts/part1/tree/P1_Candidate_Universe.csv) · [Forecasts](artifacts/part1/tree/P1_Expected_Returns.csv) · [Realised returns](artifacts/part1/tree/Actual_Returns.csv) |
| [2 · Risk model](src/sta4020_project/part2/) | The existing covariance interface supplies a monthly risk matrix for the same 50 stocks. | [Model B covariance](artifacts/part2/tree/P2_Covariance.csv) · [Calibration](part4_evaluation/reports/tree/tables/risk_calibration.csv) |
| [3 · Portfolio construction](part3_portfolio/README.md) | MVO and Black–Litterman use tree forecasts. Three other rules use the same covariance estimates. Each target weight is capped at 10%. | [Five sets of weights](artifacts/part3/tree/Portfolio_Weights.csv) · [Sensitivity tests](part4_evaluation/reports/tree/tables/portfolio_sensitivity.csv) |
| [4 · Evaluation](part4_evaluation/reports/tree/REPORT.md) | Simulate fills at the first trading close of the next month at 10 bp per side. Compare with 1/N and the top 25 and 20 tree picks. | [Monthly net returns](part4_evaluation/reports/tree/tables/oos_returns.csv) · [Attribution](part4_evaluation/reports/tree/tables/return_attribution.csv) · [Turnover](part4_evaluation/reports/tree/experiments/mvo-turnover/) |

## Out-of-sample performance

| Strategy | Net CAGR | Annual volatility | Sharpe | Max drawdown |
| --- | ---: | ---: | ---: | ---: |
| Mean-Variance Optimization | 14.89% | 34.97% | 0.507 | -42.08% |
| Black-Litterman | 8.11% | 32.45% | 0.335 | -50.61% |
| Risk Parity | 5.92% | 32.22% | 0.273 | -55.65% |
| Global Minimum Variance | 1.46% | 31.08% | 0.133 | -55.84% |
| Maximum Diversification | -4.05% | 33.50% | -0.021 | -71.85% |
| 1/N | 6.08% | 32.55% | 0.278 | -55.74% |

[Performance table](part4_evaluation/reports/tree/tables/performance_summary.csv) · [Benchmark tests](part4_evaluation/reports/tree/tables/versus_benchmark.csv) · [Ranking controls](part4_evaluation/reports/tree/tables/rank_baselines.csv) · [Cost sensitivity](part4_evaluation/reports/tree/tables/cost_sensitivity.csv)

![Cumulative net wealth](part4_evaluation/reports/tree/figures/wealth.png)

Part 1 uses month-end fills at 20 bp per side. The later execution date and 10 bp fee in Parts 3–4 explain why the top-25 return differs across tests. Five stocks use a [last-quote exit assumption](docs/TREE_EXPERIMENT.md).

## Reproduce the experiment

The published tables are ready to read. To run Parts 2–4 from the committed tree forecasts, prepare the [local data](data/README.md) and use a fresh tag for each run.

```sh
uv run --locked --extra risk --extra final sta4020-check-artifacts
uv run --locked --extra risk --extra final sta4020-run-final --tag tree-replay
```

## Group 4 presentation

[Download the 19-page PDF](docs/deliverables/Final_Slides.pdf). Both branches display the same supplied deck. Slide 12 and the [Model B calibration table](part4_evaluation/reports/tree/tables/risk_calibration.csv) differ. MVO QLIKE is −3.792 on the slide and −3.578 in the replay. Use the table for this branch. The [original report](docs/deliverables/Final_Report.pdf) covers the Fama–MacBeth experiment on main.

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
