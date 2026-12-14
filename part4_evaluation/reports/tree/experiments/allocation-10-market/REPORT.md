# Part 4 - out-of-sample performance evaluation

## Run configuration

- weights file: artifacts/part3/tree/experiments/allocation-10-market/Portfolio_Weights.csv
- expected returns: artifacts/part1/tree/P1_Expected_Returns.csv
- realised returns: data/price.h5
- assets: 50
- origins: 116
- realised months: 116
- transaction cost (bp, one-way): 10.0
- execution: next month's first trading close, per-side cash-funded cost
- first realised month: 2015-01-31
- last realised month: 2024-08-31
- tradability data: data
- monthly forecast labels: artifacts/part1/tree/Actual_Returns.csv
- cash: Uninvested cash earns zero. Missing closes are carried for valuation only.
- data availability: Monthly inputs are assumed available before execution; publication timestamps are unavailable.

## Required metrics

Every strategy uses the same eligible universe, calendar and cost model. The 1/N portfolio is the benchmark. Historical ES averages signed losses over the worst 5% of net monthly returns, with fractional weight at the cutoff. Worst monthly loss is zero if every month is nonnegative. Maximum drawdown uses compounded net wealth including the initial value of 1. Annual turnover annualizes the backtest engine's monthly traded notional (two-way buy plus sell relative to drifted pre-trade weights under per-side execution modes); cumulative cost is the sum of monthly fee fractions.

| Model | Annualized return | Annualized volatility | Sharpe ratio | Maximum drawdown | Monthly historical ES 95% | Worst monthly loss | Sortino ratio | Calmar ratio | Hit rate | Total return | Annual turnover | Cumulative cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Black-Litterman | 0.0281 | 0.3149 | 0.1767 | -0.5249 | 0.1795 | 0.2352 | 0.2880 | 0.0535 | 0.4828 | 0.3070 | 3.3657 | 0.0325 |
| Global Minimum Variance | 0.0146 | 0.3108 | 0.1331 | -0.5584 | 0.1804 | 0.2302 | 0.2117 | 0.0261 | 0.4741 | 0.1501 | 3.3891 | 0.0328 |
| Maximum Diversification | -0.0405 | 0.3350 | -0.0210 | -0.7185 | 0.1946 | 0.2588 | -0.0334 | -0.0564 | 0.4397 | -0.3294 | 2.6533 | 0.0256 |
| Mean-Variance Optimization | 0.1202 | 0.3426 | 0.4370 | -0.4735 | 0.1836 | 0.2921 | 0.7913 | 0.2538 | 0.5086 | 1.9957 | 6.3192 | 0.0611 |
| Risk Parity | 0.0592 | 0.3222 | 0.2725 | -0.5565 | 0.1850 | 0.2549 | 0.4559 | 0.1064 | 0.5172 | 0.7441 | 1.0377 | 0.0100 |
| 1/N | 0.0608 | 0.3255 | 0.2777 | -0.5574 | 0.1873 | 0.2555 | 0.4632 | 0.1091 | 0.5172 | 0.7695 | 1.1624 | 0.0112 |

## Against the 1/N benchmark

Sharpe differences are annualized and use net monthly returns less the monthly risk-free rate. The 95% percentile intervals use 4,000 paired circular block draws with seed 0. The main block length is 6 months, with 3 and 12 months for sensitivity. An interval that includes zero leaves the sign unresolved at that block length. Intervals are pointwise across strategy comparisons. Alpha uses Newey-West errors.

| Model | Excess annualized return | Tracking error | Information ratio | Sharpe difference | Sharpe 95% CI low (6m) | Sharpe 95% CI high (6m) | Sharpe 95% CI low (3m) | Sharpe 95% CI high (3m) | Sharpe 95% CI low (12m) | Sharpe 95% CI high (12m) | Alpha (annualized) | Alpha t-statistic | Beta to 1/N | Active hit rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Black-Litterman | -0.0327 | 0.1259 | -0.2760 | -0.1010 | -0.3931 | 0.1859 | -0.3522 | 0.1508 | -0.4178 | 0.2022 | -0.0248 | -0.6112 | 0.8932 | 0.4655 |
| Global Minimum Variance | -0.0462 | 0.1253 | -0.3911 | -0.1446 | -0.4221 | 0.1381 | -0.3929 | 0.1034 | -0.4367 | 0.1366 | -0.0377 | -0.9511 | 0.8820 | 0.4569 |
| Maximum Diversification | -0.1013 | 0.1000 | -0.9737 | -0.2987 | -0.5395 | -0.1342 | -0.5390 | -0.1185 | -0.5490 | -0.1570 | -0.0917 | -3.3989 | 0.9827 | 0.3621 |
| Mean-Variance Optimization | 0.0594 | 0.1269 | 0.4676 | 0.1593 | -0.0976 | 0.4164 | -0.0685 | 0.4095 | -0.0868 | 0.3999 | 0.0631 | 1.5473 | 0.9780 | 0.5345 |
| Risk Parity | -0.0016 | 0.0108 | -0.2366 | -0.0051 | -0.0295 | 0.0157 | -0.0282 | 0.0143 | -0.0319 | 0.0155 | -0.0016 | -0.4852 | 0.9896 | 0.4397 |

The CSV also includes the legacy Memmel z-statistic and p-value.

## Where the gap comes from

The gross return gap against the same 1/N benchmark splits into the a forecast tilt computed from the decision targets and a residual that also includes execution effects. The ledger separately reports the realised pre-trade and post-trade contributions to the same gross active mean.

| Model | gap_annualized | signal_annualized | forecast_residual_annualized | signal_share | gap_hit_rate | mean_forecast_dispersion | mean_realised_dispersion | pre_trade_gap_annualized | post_trade_gap_annualized |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Black-Litterman | -0.0325 | -0.0135 | -0.0190 | 0.4155 | 0.4655 | 0.0101 | 0.1189 | -0.0028 | -0.0297 |
| Global Minimum Variance | -0.0468 | -0.0240 | -0.0228 | 0.5133 | 0.4569 | 0.0101 | 0.1189 | -0.0042 | -0.0425 |
| Maximum Diversification | -0.0959 | -0.0534 | -0.0425 | 0.5571 | 0.3621 | 0.0101 | 0.1189 | -0.0051 | -0.0908 |
| Mean-Variance Optimization | 0.0646 | 0.0539 | 0.0107 | 0.8345 | 0.5345 | 0.0101 | 0.1189 | -0.0004 | 0.0650 |
| Risk Parity | -0.0027 | -0.0022 | -0.0005 | 0.8269 | 0.4397 | 0.0101 | 0.1189 | -0.0005 | -0.0021 |

## Weight behaviour

`max_weight` and `cash_weight` are fractions of post-trade NAV (matching `execution.csv`). `turnover` is the one-way L1 change between consecutive post-trade stock weights (excluding intra-month drift), whereas `realized_turnover` reports the drift-adjusted traded notional from the backtest ledger.

### Black-Litterman

| Model | mean | std | min | max |
| --- | --- | --- | --- | --- |
| hhi | 0.0671 | 0.0093 | 0.0422 | 0.0831 |
| effective_n | 15.2469 | 2.5624 | 12.0354 | 23.7065 |
| max_weight | 0.0957 | 0.0091 | 0.0703 | 0.1512 |
| cash_weight | 0.0007 | 0.0067 | 0.0000 | 0.0703 |
| non_zero | 23.4655 | 4.7884 | 15.0000 | 38.0000 |
| turnover | 0.1337 | 0.0572 | 0.0341 | 0.2704 |
| realized_turnover | 0.2805 | 0.1212 | 0.1027 | 0.9990 |
| corr_weight_forecast | -0.0566 | 0.1584 | -0.4000 | 0.2383 |

### Global Minimum Variance

| Model | mean | std | min | max |
| --- | --- | --- | --- | --- |
| hhi | 0.0681 | 0.0072 | 0.0467 | 0.0847 |
| effective_n | 14.8716 | 1.7677 | 11.8108 | 21.4063 |
| max_weight | 0.0972 | 0.0080 | 0.0740 | 0.1541 |
| cash_weight | 0.0005 | 0.0043 | 0.0000 | 0.0439 |
| non_zero | 22.8879 | 3.8669 | 16.0000 | 36.0000 |
| turnover | 0.1415 | 0.0585 | 0.0384 | 0.3158 |
| realized_turnover | 0.2824 | 0.1192 | 0.0764 | 0.9990 |
| corr_weight_forecast | -0.1108 | 0.1414 | -0.4073 | 0.1821 |

### Maximum Diversification

| Model | mean | std | min | max |
| --- | --- | --- | --- | --- |
| hhi | 0.0707 | 0.0052 | 0.0578 | 0.0872 |
| effective_n | 14.2220 | 1.0637 | 11.4625 | 17.2988 |
| max_weight | 0.0983 | 0.0061 | 0.0746 | 0.1184 |
| cash_weight | 0.0003 | 0.0023 | 0.0000 | 0.0195 |
| non_zero | 19.4655 | 1.8151 | 16.0000 | 24.0000 |
| turnover | 0.1074 | 0.0463 | 0.0421 | 0.3154 |
| realized_turnover | 0.2211 | 0.1107 | 0.1015 | 0.9990 |
| corr_weight_forecast | -0.2628 | 0.1251 | -0.5022 | 0.1209 |

### Mean-Variance Optimization

| Model | mean | std | min | max |
| --- | --- | --- | --- | --- |
| hhi | 0.0706 | 0.0073 | 0.0546 | 0.0838 |
| effective_n | 14.3205 | 1.5540 | 11.9358 | 18.3190 |
| max_weight | 0.0965 | 0.0075 | 0.0785 | 0.1448 |
| cash_weight | 0.0004 | 0.0033 | 0.0000 | 0.0341 |
| non_zero | 21.1121 | 3.0977 | 14.0000 | 28.0000 |
| turnover | 0.2523 | 0.1029 | 0.0712 | 0.5632 |
| realized_turnover | 0.5266 | 0.2047 | 0.1583 | 1.1311 |
| corr_weight_forecast | 0.2759 | 0.1426 | -0.0597 | 0.6901 |

### Risk Parity

| Model | mean | std | min | max |
| --- | --- | --- | --- | --- |
| hhi | 0.0224 | 0.0013 | 0.0201 | 0.0251 |
| effective_n | 44.8483 | 2.5727 | 39.8620 | 49.8624 |
| max_weight | 0.0335 | 0.0058 | 0.0223 | 0.0436 |
| cash_weight | 0.0001 | 0.0005 | 0.0000 | 0.0050 |
| non_zero | 45.6983 | 2.3265 | 42.0000 | 50.0000 |
| turnover | 0.0256 | 0.0157 | 0.0059 | 0.0808 |
| realized_turnover | 0.0865 | 0.0907 | 0.0258 | 0.9990 |
| corr_weight_forecast | -0.0003 | 0.1141 | -0.3314 | 0.4216 |
