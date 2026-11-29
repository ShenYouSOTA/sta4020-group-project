# Final experiment design

Freeze the Part 1 extension before fitting. Add six accounting candidates to the
existing eleven: book-to-market (`book_value_to_total_mktcap_mrq`), earnings
yield (`net_profit_to_total_mktcap_ttm`), return on invested capital
(`return_on_invested_capital_ttm`), gross profitability
(`gross_profit_to_asset_ttm`), accruals (`accrual_to_asset_ttm`), and leverage
(`total_liab_to_total_asset_mrq`). All enter with a one-calendar-month lag.
Use the existing broad eligible cross-section, rank scoring, coverage filters,
BY selection and 72-month FM ridge. Compare with the eleven-candidate model and
a trailing 72-month asset mean ending in the month before the origin. Keep the
original 50-stock pool for all runs.

Promote the extension only if its paired monthly Rank IC gain has a positive
six-month block-bootstrap 95% interval, its mean IC gain is positive in the
months at or above median broad descriptor coverage (including ties), and its net mean-variance Sharpe at 10 bp is
at least the existing FM Sharpe. Break ties in favor of the original FM. Also report conditional portfolio
metrics in realization years whose mean eligible-universe coverage is at or
above the annual median. Keep the original training and execution paths so
the year restriction changes only the reported evaluation months.

For Part 2 B select up to 800 largest positive-cap names with observed
formation-month styles after composite aggregation. Select by formation-month
data, then use observable next-month returns for the realized WLS fit. Use
the broad sample's normalization to map the fixed-pool styles into the same
factor coordinates. Forecast with expanding sample factor covariance and
expanding fixed-pool residual variances. Compare all four covariance methods
with identical portfolio settings (risk aversion 5, 10% target cap and a
uniform Black–Litterman prior). Black–Litterman converts total views to excess
returns using the most recent observed monthly risk-free return. Use the common equal-weight target to assess
variance forecasts across methods, alongside realized strategy volatility.

The primary final runs use B. Report the annualized volatility of gross realized
returns alongside predicted volatility, with a Mincer–Zarnowitz regression and
a calibration error test. Portfolio sensitivities vary risk aversion (2, 5,
10), the Black–Litterman prior (uniform or market capitalization), and costs.

## Order timing

1. **Decision.** After the last trading close of month `t`, Part 3 computes
   targets using the completed month's risk and market inputs once available.
   Part 1 signals retain their original forecast labels.
2. **Submission.** Freeze targets and submit orders before the applicable
   closing-auction order cutoff on the first trading day of month `t+1`.
   All decision inputs must be available before submission. If an input
   misses the cutoff, keep the prior holdings at that close.
3. **Execution.** The five portfolios and eligible 1/N simulate fills at
   that day's close. The execution-day quote and trading flags confirm fills
   and may leave orders unfilled. They do not enter target construction.

The daily backtest models the decision and execution dates. It assumes
submission before the cutoff and timely publication of the month-end inputs.
The dataset has no intraday order or vendor release timestamps to verify those
assumptions or automatically defer an order when an input is late.
The first decision uses the December 31, 2014 close, with orders assumed
submitted before the closing-auction cutoff on January 5, 2015 and fills
simulated at that day's close.

An unavailable close or
an untradable flag freezes the position; a new blacklist flag blocks increases.
Mark missing closes at the last valid adjusted close for valuation. Unfilled
purchases leave cash, which earns zero. The cash budget charges 10 bp on
market buy and sell notionals. Old holdings earn returns through the
execution close, and post-trade holdings earn the rest of the calendar
month's return. The 10% bound applies to optimized target weights.

At the May 2023 decision, the 300330.SZ delisting follows the existing
vendor mark proxy, with any remaining position booked as a separate cash
settlement at the scheduled June rebalance.

## MVO turnover sensitivity

Compare `c = 0` with `c = 0.001` on the same realized months, selected
forecast, B covariance, risk aversion, target cap and decision eligibility.
Add `c × sum(abs(target_stock_weight - reference_stock_weight))` to the MVO
loss. Each strategy starts entirely in cash. At later decisions the reference
is its own actual holdings, including frozen names and cash from unfilled
orders, marked through the decision month's final close. Cash is included in
NAV. The L1 sum is over stocks and captures purchases financed with cash.
Next-month quotes and flags enter after the target is set.

Both paths incur 10 bp per side on actual fills. Report planned turnover,
annualized realized turnover, cumulative monthly fee fractions, net annualized
return, Sharpe and drawdown. Treat this as a fixed-coefficient sensitivity on
the main experiment window. The forecast-selection and input-availability
limitations of that window also apply here.
