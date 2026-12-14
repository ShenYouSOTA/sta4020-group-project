# Regression Tree experiment / 回归树实验

The `tree` snapshot uses the same model for initial stock selection and monthly return forecasts. All five strategies and 1/N share the same 50-stock universe. MVO and Black–Litterman use predicted returns. GMV, maximum diversification and risk parity use covariance estimates alone. The [main branch](https://github.com/ShenYouSOTA/sta4020-group-project/tree/main) owns the Fama–MacBeth experiment.

回归树独立选出 50 只股票，与原 Fama–MacBeth 股票池重合 13 只。以下结果对应 2015 年 1 月到 2024 年 8 月的 116 个月。Part 3 和 Part 4 采用月末决策、下一交易日收盘成交、单边 10 bp 成本。Part 1 的月末成交、单边 20 bp 只用于选股对照。

| Part | Code | Published results |
| --- | --- | --- |
| 1 | [Tree notebook](../part1_return_model/notebooks/Part1_Return_Model_Tree.ipynb) | [Pool](../artifacts/part1/tree/P1_Candidate_Universe.csv) · [Forecasts](../artifacts/part1/tree/P1_Expected_Returns.csv) · [Realised returns](../artifacts/part1/tree/Actual_Returns.csv) |
| 2 | [Risk models](../src/sta4020_project/part2/) | [Model B covariance](../artifacts/part2/tree/P2_Covariance.csv) · [Calibration](../part4_evaluation/reports/tree/tables/risk_calibration.csv) |
| 3 | [Portfolio construction](../part3_portfolio/Part3.py) | [Portfolio weights](../artifacts/part3/tree/Portfolio_Weights.csv) · [Risk aversion and prior tests](../part4_evaluation/reports/tree/tables/portfolio_sensitivity.csv) |
| 4 | [Backtest and attribution](../src/sta4020_project/part4/) | [Report](../part4_evaluation/reports/tree/REPORT.md) · [Tables](../part4_evaluation/reports/tree/tables/) · [Charts](../part4_evaluation/reports/tree/figures/) · [Experiments](../part4_evaluation/reports/tree/experiments/) |

## Net results / 扣费后表现

| Strategy | CAGR | Sharpe |
| --- | ---: | ---: |
| MVO (λ = 5) | 14.89% | 0.507 |
| Black–Litterman | 8.11% | 0.335 |
| Risk parity | 5.92% | 0.273 |
| GMV | 1.46% | 0.133 |
| Maximum diversification | −4.05% | −0.021 |
| 1/N | 6.08% | 0.278 |
| Tree top 25 | 13.20% | 0.469 |
| Tree top 20 | 17.81% | 0.585 |

[Strategy results](../part4_evaluation/reports/tree/tables/performance_summary.csv) · [Ranking baselines](../part4_evaluation/reports/tree/tables/rank_baselines.csv) · [Paired comparisons](../part4_evaluation/reports/tree/tables/versus_benchmark.csv) · [Costs](../part4_evaluation/reports/tree/tables/cost_sensitivity.csv) · [Turnover penalty](../part4_evaluation/reports/tree/experiments/mvo-turnover/)

The six-month block bootstrap gives a 95% interval of −0.012 to 0.474 for the MVO minus 1/N Sharpe difference. The same 116 months informed model selection. The top-20 check is exploratory.

**Exit assumption / 退出假设** — Five price histories end early. The replay uses the [last quoted month](../part4_evaluation/reports/tree/tables/terminal_quote_proxy.csv) retrospectively to stop allocations and freeze specific variance. Any residual shares settle at their last mark. Actual liquidation proceeds are unverified. 五只股票按末次报价月份模拟退出，最后报价代替实际清算价格。该处理使用事后信息，解读结果时应考虑这一局限。

## Reproduce / 复现

From the repository root, place the [local data](../data/README.md) including `data/addition/descriptors.zip` under `data/`. Install system `unzip` with Deflate64 support. The [runner](../src/sta4020_project/pipeline/final.py) reads the published Part 1 tree files and rebuilds Parts 2–4. It rejects existing output directories and tags outside the tree namespace.

在仓库根目录运行以下命令。默认读取已提交的回归树输入文件，输出分别放在 Part 2、3、4 对应的 `tree-replay` 子目录。再次运行时换用新标签，例如 `tree-replay-2`。原始数据需按[数据说明](../data/README.zh-CN.md)在本地另行准备。

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install numpy==1.26.4 pandas==2.2.3 scipy==1.15.1 h5py==3.13.0 matplotlib==3.10.7 scikit-learn==1.6.1 threadpoolctl==3.5.0
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
PYTHONPATH=src:part2_risk_model/src python -m sta4020_project.pipeline.final --tag tree-replay
```

To check the published snapshot without raw data, run the following command.

```sh
uv run --locked sta4020-check-artifacts \
  --expected artifacts/part1/tree/P1_Expected_Returns.csv \
  --actual artifacts/part1/tree/Actual_Returns.csv \
  --covariance artifacts/part2/tree/P2_Covariance.csv \
  --weights artifacts/part3/tree/Portfolio_Weights.csv
```

[Run settings and input fingerprints](../part4_evaluation/reports/tree/tree_run.json). The Part 1 tree notebook uses 60 boosting iterations, learning rate 0.08, maximum depth 3 and 250 observations per leaf. The ridge setting in the shared configuration pertains to the linear comparison.
