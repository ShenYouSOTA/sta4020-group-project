# Part 3 · Portfolios for the regression-tree universe

[简体中文](README.zh-CN.md) · [Published targets](../artifacts/part3/tree/Portfolio_Weights.csv) · [Part 4 evaluation](../part4_evaluation/reports/tree/REPORT.md)

MVO takes [tree forecasts](../artifacts/part1/tree/P1_Expected_Returns.csv) as expected returns. Black–Litterman uses them as views. Minimum variance, maximum diversification and risk parity use only the [Model B covariance](../artifacts/part2/tree/P2_Covariance.csv) for the same stocks. All targets are long-only, fully invested and capped at 10% per name.

[Run the complete experiment](../docs/TREE_EXPERIMENT.md) to rebuild risk estimates, compare BL priors and risk aversion, and test the turnover penalty. To replay the base strategies using the published covariance, run the following commands from the repository root with [local data](../data/README.md).

```sh
uv run --locked python part3_portfolio/Part3.py
uv run --locked --extra final sta4020-evaluate --weights artifacts/part3/tree-local/Portfolio_Weights.csv
```

The first command writes month-end targets to `artifacts/part3/tree-local/`. The second simulates fills at the next close with 10 bp per side and writes to `part4_evaluation/reports/tree-local/`. Running the evaluator without a weights argument uses the published tree weights.
