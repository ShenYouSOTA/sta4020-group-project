# Part 3 · 回归树股票池的组合配置

[English](README.md) · [已发布的目标权重](../artifacts/part3/tree/Portfolio_Weights.csv) · [Part 4 评测](../part4_evaluation/reports/tree/REPORT.md)

均值方差优化使用[树模型预测](../artifacts/part1/tree/P1_Expected_Returns.csv)作为预期收益，Black–Litterman 用它构建收益观点。最小方差、最大分散化和风险平价仅使用同一股票池的 [Model B 协方差](../artifacts/part2/tree/P2_Covariance.csv)。五种方法均要求权重非负、合计为 1、单股目标权重不超过 10%。

[完整实验](../docs/TREE_EXPERIMENT.md)会重算风险矩阵，检验风险厌恶系数、BL 先验和换手惩罚。若只需从已发布的协方差重跑基础策略，准备好[本地数据](../data/README.zh-CN.md)后在根目录执行以下命令。

```sh
uv run --locked python part3_portfolio/Part3.py
uv run --locked --extra final sta4020-evaluate --weights artifacts/part3/tree-local/Portfolio_Weights.csv
```

第一步将月末目标权重写入 `artifacts/part3/tree-local/`。第二步按下一交易日收盘价模拟交易，单边成本 10 bp，写入 `part4_evaluation/reports/tree-local/`。省略权重参数时，评测命令读取已发布的树模型权重。
