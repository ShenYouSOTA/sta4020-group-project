# STA4020 · 回归树选股与组合回测

[English](README.md) · **简体中文** · [Fama–MacBeth 主分支](https://github.com/ShenYouSOTA/sta4020-group-project/tree/main)

本分支用回归树选出 50 只 A 股，并逐月预测同一股票池的收益。2015 年 1 月至 2024 年 8 月共 116 个月，均值方差组合扣费后年化收益为 **14.89%**，同池等权基准为 **6.08%**。两者的夏普差为 0.229，六个月分块法的 95% 区间为 [−0.012, 0.474]，包含零。

[汇报 PDF（19 页）](docs/deliverables/Final_Slides.pdf) · [运行代码](src/sta4020_project/pipeline/final.py) · [复现操作与参数](docs/TREE_EXPERIMENT.md) · [全部回测表格](part4_evaluation/reports/tree/tables/)

## 四个部分如何衔接

| 部分 | 方法 | 数据 |
| --- | --- | --- |
| [1 · 预期收益](part1_return_model/README.md) | 2014 年 12 月用回归树独立选池。随后每月用 72 个月历史数据重新训练。线性模型仅用于第一部分对照。 | [固定股票池](artifacts/part1/tree/P1_Candidate_Universe.csv) · [预测](artifacts/part1/tree/P1_Expected_Returns.csv) · [实际收益](artifacts/part1/tree/Actual_Returns.csv) |
| [2 · 风险估计](src/sta4020_project/part2/) | 保留原协方差接口，为树模型的 50 只股票估计每月的风险矩阵。 | [Model B 协方差](artifacts/part2/tree/P2_Covariance.csv) · [校准结果](part4_evaluation/reports/tree/tables/risk_calibration.csv) |
| [3 · 组合构建](part3_portfolio/README.zh-CN.md) | MVO 和 Black–Litterman 使用树预测。另三种方法使用同池协方差。单股目标上限 10%。 | [五种策略权重](artifacts/part3/tree/Portfolio_Weights.csv) · [参数敏感性](part4_evaluation/reports/tree/tables/portfolio_sensitivity.csv) |
| [4 · 绩效评估](part4_evaluation/reports/tree/REPORT.md) | 次月首个交易日收盘成交，单边成本 10 bp。对比同池等权、树排名前 25 和前 20 的组合。 | [月度净收益](part4_evaluation/reports/tree/tables/oos_returns.csv) · [收益归因](part4_evaluation/reports/tree/tables/return_attribution.csv) · [换手实验](part4_evaluation/reports/tree/experiments/mvo-turnover/) |

## 样本外结果

| 策略 | 净年化收益 | 年化波动 | 夏普比率 | 最大回撤 |
| --- | ---: | ---: | ---: | ---: |
| Mean-Variance Optimization | 14.89% | 34.97% | 0.507 | -42.08% |
| Black-Litterman | 8.11% | 32.45% | 0.335 | -50.61% |
| Risk Parity | 5.92% | 32.22% | 0.273 | -55.65% |
| Global Minimum Variance | 1.46% | 31.08% | 0.133 | -55.84% |
| Maximum Diversification | -4.05% | 33.50% | -0.021 | -71.85% |
| 1/N | 6.08% | 32.55% | 0.278 | -55.74% |

[绩效原表](part4_evaluation/reports/tree/tables/performance_summary.csv) · [基准检验](part4_evaluation/reports/tree/tables/versus_benchmark.csv) · [排名对照](part4_evaluation/reports/tree/tables/rank_baselines.csv) · [交易成本](part4_evaluation/reports/tree/tables/cost_sensitivity.csv)

![扣费后累计净值](part4_evaluation/reports/tree/figures/wealth.png)

第一部分等权选股检验按月末成交、单边 20 bp 计算。第三、四部分使用延迟成交和 10 bp，因此两处的前 25 名组合收益不同。五只股票用末次报价月份模拟退出，详见[退出假设](docs/TREE_EXPERIMENT.md)。

## 复现

已有结果可直接打开。重跑需要另行准备[本地原始数据](data/README.zh-CN.md)。以下命令从已提交的树预测开始，运行第 2–4 部分。每次使用新的标签，避免覆盖已发布的结果。

```sh
uv run --locked --extra risk --extra final sta4020-check-artifacts
uv run --locked --extra risk --extra final sta4020-run-final --tag tree-replay
```

## 第 4 组演示文稿

[下载 19 页 PDF](docs/deliverables/Final_Slides.pdf)。两个分支展示同一份小组演示文稿。第 12 页的风险损失与仓库 [Model B 校准表](part4_evaluation/reports/tree/tables/risk_calibration.csv) 有差异，例如 MVO 的 QLIKE 分别是 −3.792 和 −3.578。复现本分支时请以表格为准。[原报告](docs/deliverables/Final_Report.pdf) 沿用主分支的 Fama–MacBeth 实验。

<details>
<summary><strong>展开全部 19 页演示文稿</strong></summary>

<table>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=1"><img src="docs/previews/slides_p1.png" alt="第 1 页" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=2"><img src="docs/previews/slides_p2.png" alt="第 2 页" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=3"><img src="docs/previews/slides_p3.png" alt="第 3 页" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=4"><img src="docs/previews/slides_p4.png" alt="第 4 页" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=5"><img src="docs/previews/slides_p5.png" alt="第 5 页" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=6"><img src="docs/previews/slides_p6.png" alt="第 6 页" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=7"><img src="docs/previews/slides_p7.png" alt="第 7 页" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=8"><img src="docs/previews/slides_p8.png" alt="第 8 页" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=9"><img src="docs/previews/slides_p9.png" alt="第 9 页" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=10"><img src="docs/previews/slides_p10.png" alt="第 10 页" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=11"><img src="docs/previews/slides_p11.png" alt="第 11 页" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=12"><img src="docs/previews/slides_p12.png" alt="第 12 页" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=13"><img src="docs/previews/slides_p13.png" alt="第 13 页" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=14"><img src="docs/previews/slides_p14.png" alt="第 14 页" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=15"><img src="docs/previews/slides_p15.png" alt="第 15 页" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=16"><img src="docs/previews/slides_p16.png" alt="第 16 页" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=17"><img src="docs/previews/slides_p17.png" alt="第 17 页" /></a></td>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=18"><img src="docs/previews/slides_p18.png" alt="第 18 页" /></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/deliverables/Final_Slides.pdf#page=19"><img src="docs/previews/slides_p19.png" alt="第 19 页" /></a></td>
  </tr>
</table>

</details>
