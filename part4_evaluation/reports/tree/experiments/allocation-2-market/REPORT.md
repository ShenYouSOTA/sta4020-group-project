# Part 4 - out-of-sample performance evaluation

## Run configuration

- weights file: artifacts/part3/tree/experiments/allocation-2-market/Portfolio_Weights.csv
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
| Black-Litterman | 0.1507 | 0.3328 | 0.5211 | -0.4556 | 0.1688 | 0.2767 | 0.9825 | 0.3307 | 0.5259 | 2.8841 | 7.4114 | 0.0716 |
| Global Minimum Variance | 0.0146 | 0.3108 | 0.1331 | -0.5584 | 0.1804 | 0.2302 | 0.2117 | 0.0261 | 0.4741 | 0.1501 | 3.3891 | 0.0328 |
| Maximum Diversification | -0.0405 | 0.3350 | -0.0210 | -0.7185 | 0.1946 | 0.2588 | -0.0334 | -0.0564 | 0.4397 | -0.3294 | 2.6533 | 0.0256 |
| Mean-Variance Optimization | 0.1927 | 0.3606 | 0.6058 | -0.4381 | 0.1826 | 0.3123 | 1.1929 | 0.4399 | 0.5259 | 4.4948 | 10.8001 | 0.1044 |
| Risk Parity | 0.0592 | 0.3222 | 0.2725 | -0.5565 | 0.1850 | 0.2549 | 0.4559 | 0.1064 | 0.5172 | 0.7441 | 1.0377 | 0.0100 |
| 1/N | 0.0608 | 0.3255 | 0.2777 | -0.5574 | 0.1873 | 0.2555 | 0.4632 | 0.1091 | 0.5172 | 0.7695 | 1.1624 | 0.0112 |

## Against the 1/N benchmark

Sharpe differences are annualized and use net monthly returns less the monthly risk-free rate. The 95% percentile intervals use 4,000 paired circular block draws with seed 0. The main block length is 6 months, with 3 and 12 months for sensitivity. An interval that includes zero leaves the sign unresolved at that block length. Intervals are pointwise across strategy comparisons. Alpha uses Newey-West errors.

| Model | Excess annualized return | Tracking error | Information ratio | Sharpe difference | Sharpe 95% CI low (6m) | Sharpe 95% CI high (6m) | Sharpe 95% CI low (3m) | Sharpe 95% CI high (3m) | Sharpe 95% CI low (12m) | Sharpe 95% CI high (12m) | Alpha (annualized) | Alpha t-statistic | Beta to 1/N | Active hit rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Black-Litterman | 0.0899 | 0.1193 | 0.6957 | 0.2434 | -0.0105 | 0.4800 | 0.0143 | 0.4868 | -0.0055 | 0.4561 | 0.0906 | 2.2104 | 0.9554 | 0.5948 |
| Global Minimum Variance | -0.0462 | 0.1253 | -0.3911 | -0.1446 | -0.4221 | 0.1381 | -0.3929 | 0.1034 | -0.4367 | 0.1366 | -0.0377 | -0.9511 | 0.8820 | 0.4569 |
| Maximum Diversification | -0.1013 | 0.1000 | -0.9737 | -0.2987 | -0.5395 | -0.1342 | -0.5390 | -0.1185 | -0.5490 | -0.1570 | -0.0917 | -3.3989 | 0.9827 | 0.3621 |
| Mean-Variance Optimization | 0.1319 | 0.1229 | 1.0414 | 0.3281 | 0.1233 | 0.5619 | 0.1181 | 0.5609 | 0.1526 | 0.5199 | 0.1315 | 3.2166 | 1.0421 | 0.6034 |
| Risk Parity | -0.0016 | 0.0108 | -0.2366 | -0.0051 | -0.0295 | 0.0157 | -0.0282 | 0.0143 | -0.0319 | 0.0155 | -0.0016 | -0.4852 | 0.9896 | 0.4397 |

The CSV also includes the legacy Memmel z-statistic and p-value.

## Where the gap comes from

The gross return gap against the same 1/N benchmark splits into the a forecast tilt computed from the decision targets and a residual that also includes execution effects. The ledger separately reports the realised pre-trade and post-trade contributions to the same gross active mean.

| Model | gap_annualized | signal_annualized | forecast_residual_annualized | signal_share | gap_hit_rate | mean_forecast_dispersion | mean_realised_dispersion | pre_trade_gap_annualized | post_trade_gap_annualized |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Black-Litterman | 0.0894 | 0.0658 | 0.0236 | 0.7363 | 0.5948 | 0.0101 | 0.1189 | 0.0042 | 0.0852 |
| Global Minimum Variance | -0.0468 | -0.0240 | -0.0228 | 0.5133 | 0.4569 | 0.0101 | 0.1189 | -0.0042 | -0.0425 |
| Maximum Diversification | -0.0959 | -0.0534 | -0.0425 | 0.5571 | 0.3621 | 0.0101 | 0.1189 | -0.0051 | -0.0908 |
| Mean-Variance Optimization | 0.1378 | 0.1103 | 0.0275 | 0.8003 | 0.6034 | 0.0101 | 0.1189 | 0.0038 | 0.1341 |
| Risk Parity | -0.0027 | -0.0022 | -0.0005 | 0.8269 | 0.4397 | 0.0101 | 0.1189 | -0.0005 | -0.0021 |

## Weight behaviour

`max_weight` and `cash_weight` are fractions of post-trade NAV (matching `execution.csv`). `turnover` is the one-way L1 change between consecutive post-trade stock weights (excluding intra-month drift), whereas `realized_turnover` reports the drift-adjusted traded notional from the backtest ledger.

### Black-Litterman

| Model | mean | std | min | max |
| --- | --- | --- | --- | --- |
| hhi | 0.0662 | 0.0113 | 0.0311 | 0.0861 |
| effective_n | 15.6186 | 3.1713 | 11.6154 | 32.2035 |
| max_weight | 0.0950 | 0.0074 | 0.0663 | 0.1026 |
| cash_weight | 0.0004 | 0.0022 | 0.0000 | 0.0200 |
| non_zero | 22.9655 | 4.6995 | 15.0000 | 45.0000 |
| turnover | 0.2965 | 0.1278 | 0.0782 | 0.6402 |
| realized_turnover | 0.6176 | 0.2514 | 0.1705 | 1.2879 |
| corr_weight_forecast | 0.3567 | 0.1619 | 0.0657 | 0.7966 |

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
| hhi | 0.0817 | 0.0064 | 0.0651 | 0.0970 |
| effective_n | 12.3153 | 0.9888 | 10.3072 | 15.3653 |
| max_weight | 0.0974 | 0.0063 | 0.0787 | 0.1176 |
| cash_weight | 0.0008 | 0.0074 | 0.0000 | 0.0765 |
| non_zero | 15.2672 | 1.7809 | 11.0000 | 19.0000 |
| turnover | 0.4428 | 0.1215 | 0.1320 | 0.8185 |
| realized_turnover | 0.9000 | 0.2463 | 0.2863 | 1.6355 |
| corr_weight_forecast | 0.5136 | 0.0955 | 0.2681 | 0.6774 |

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
