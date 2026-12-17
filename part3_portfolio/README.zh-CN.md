# 第 3 部分：投资组合构建

[English](README.md) | 简体中文

`Part3.py` 基于第 1 部分预期收益与第 2 部分协方差，在每个调仓月构建五个纯多头组合，输出供第 4 部分评估的权重。

## 相对原交付版本的调整

- 命令行参数默认相对于仓库根目录，取代工作目录文件名与模块全局变量。
- 移除 `Performance_Summary.csv`；正式指标、交易成本与 1/N 基准统一由第 4 部分计算。
- 校验缺失输入与不完整协方差块，并输出具体资产与日期诊断。
- 五种组合优化目标保持不变。

## 用法

将 Model B 写入本次运行专用路径，再将该文件显式传给组合配置器。下例使用 `main` 的 FM 预测输入。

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
    --output-dir /tmp/part3                          # 模拟产物
~~~

主流程的收益输入为 `artifacts/part1/P1_Expected_Returns.csv` 与 `artifacts/part1/Actual_Returns.csv`。命令中显式指定的协方差路径标识实际使用的风险模型。

主预测默认按月末黑名单与不可交易标记筛选资产；自定义预测需在 Part 3 与 Part 4 同时传入 `--tradability-data`。使用 `--max-weight 0.10` 应用 10% 单股权重上限。

使用延后成交时，传入 `--weights-only`，并用 Part 4 的 `--next-month-close` 评估目标权重。权重日期标记决策月，实际成交日期由 Part 4 记录。

## MVO 换手惩罚实验

最终流程还将 MVO 与 FM 排名前 25、前 20 的可交易股票等权组合比较。两条排序对照沿用同一成交日历、可交易掩码和费用，主基准仍为 1/N。BL 后验均值中共同尺度 $\tau$ 约去，观点误差的相对尺度为 $2\,\mathrm{diag}(\Sigma)$，配置使用原始协方差。[实验协议](../docs/FINAL_EXPERIMENT_DESIGN.md)

在锁定的 risk 和 final 环境中运行 `sta4020-run-final --tag final-mvo-turnover --mvo-turnover-penalty 0.001`。流水线把 Part 4 上次模拟成交后留下的持仓与现金传入下一次 Part 3 决策。惩罚项为 `c × sum(abs(目标股票权重 - 参考股票权重))`。参考权重按决策月最后一个交易日收盘价估值，分母为含现金的组合净值。不可纳入目标的股票权重固定为零，已有仓位对应的惩罚是目标函数中的常数。目标权重之和为 1，交易资格和权重上限沿用基线设置。

## 输出

| 文件 | 列 | 用途 |
| --- | --- | --- |
| `Portfolio_Weights.csv` | Date, Model, Asset, Weight | 第 4 部分输入 |
| `OOS_Portfolio_Returns.csv` | Date, Model, Portfolio_Return | 仅作核对 |
| `Forecast_Portfolio_Metrics.csv` | Date, Model, Expected_Return, Expected_Volatility | 预测诊断 |
| `Tradability_Diagnostics.csv` | Date, Excluded_Assets | 启用交易限制时生成 |

权重纯多头且按 `(Date, Model)` 归一化为 1。交易成本、1/N 基准与统计检验由第 4 部分处理。
