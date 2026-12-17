# Part 3 - Portfolio Construction

English | [简体中文](README.zh-CN.md)

`Part3.py` builds five long-only portfolios per rebalancing month from Part 1 expected returns and Part 2 covariances, writing weights for Part 4 evaluation.

## Changes from Delivered Version

- CLI arguments use repository-relative defaults instead of working-directory filenames or module globals.
- Removed `Performance_Summary.csv`; formal metrics, transaction costs, and the 1/N benchmark live in Part 4.
- Validates missing inputs and incomplete covariance blocks with explicit asset/date diagnostics.
- Five portfolio objectives remain unchanged.

## Usage

Build Model B into a run-specific path and pass that same file to the allocator. This example uses the main FM return inputs.

~~~bash
uv run --locked --extra risk sta4020-build-risk --method broad-factor \
    --output artifacts/part2/final-part3-example/P2_Covariance.csv
uv run --locked --extra risk python part3_portfolio/Part3.py \
    --covariance artifacts/part2/final-part3-example/P2_Covariance.csv \
    --risk-free-data data/risk_free.csv --max-weight 0.10 --weights-only \
    --output-dir artifacts/part3/final-part3-example

uv run python part3_portfolio/Part3.py \
    --expected artifacts/sample/P1_Expected_Returns.csv \
    --covariance artifacts/sample/P2_Covariance.csv \
    --actual artifacts/sample/Actual_Returns.csv \
    --output-dir /tmp/part3                          # mock artifacts
~~~

The main return inputs are `artifacts/part1/P1_Expected_Returns.csv` and `artifacts/part1/Actual_Returns.csv`. The covariance path in the command identifies the model actually used.

The main forecast applies month-end vendor blacklist and untradable flags; pass `--tradability-data` to both Part 3 and Part 4 for custom forecasts. Use `--max-weight 0.10` for the 10% single-name cap.

For delayed execution, pass `--weights-only` and evaluate the targets with Part 4's `--next-month-close`. Weight dates identify the decision month. Part 4 records the execution dates.

## MVO turnover experiment

The final run also compares MVO with monthly equal weights on the top 25 and top 20 eligible FM scores. Both controls share the execution dates, eligibility masks, and fee model. The 1/N benchmark remains the primary reference. The BL mean uses a relative view-error matrix of $2\,\mathrm{diag}(\Sigma)$ because the common $\tau$ scale cancels. The optimizer uses the original covariance. [Experiment design](../docs/FINAL_EXPERIMENT_DESIGN.md)

Use `sta4020-run-final --tag final-mvo-turnover --mvo-turnover-penalty 0.001`
in the locked risk and final environment. The combined run feeds the actual
positions and cash from Part 4 back into the next month's Part 3 decision.
The penalty is `c × sum(abs(target_stock_weight - reference_stock_weight))`.
Reference weights are marked at the decision close and expressed as fractions
of total NAV, including cash. An ineligible holding has a zero target and
contributes a constant to the loss. Target weights sum to one and observe
the same eligibility rules and cap as the baseline.

## Outputs

| File | Columns | Consumer |
| --- | --- | --- |
| `Portfolio_Weights.csv` | Date, Model, Asset, Weight | Part 4 |
| `OOS_Portfolio_Returns.csv` | Date, Model, Portfolio_Return | reconciliation only |
| `Forecast_Portfolio_Metrics.csv` | Date, Model, Expected_Return, Expected_Volatility | forecast diagnostics |
| `Tradability_Diagnostics.csv` | Date, Excluded_Assets | generated when vendor flags are active |

Weights are long-only and sum to 1 per `(Date, Model)`. Part 4 handles costs, 1/N, and statistical tests.
