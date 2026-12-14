# Part 1 · 回归树预期收益

本分支从 [回归树 notebook](notebooks/Part1_Return_Model_Tree.ipynb) 导出固定的 50 只股票、116 期月度预测及对应的实际收益。Part 2–4 只读取 [artifacts/part1/tree/](../artifacts/part1/tree/)。预测表的 2014-12-31 对应收益表的 2015-01-31。

| 用途 | 模型 | 分析 |
| --- | --- | --- |
| 本分支主模型 | [Regression Tree](notebooks/Part1_Return_Model_Tree.ipynb) | [树模型分析](notebooks/analysis_tree.ipynb) |
| 第一部分对照 | [Fama–MacBeth](notebooks/Part1_Return_Model.ipynb) | [线性模型分析](notebooks/analysis.ipynb) |

两个模型在 2014 年 12 月 30 日各自从 2,178 只股票中独立锁定 50 只，重合 13 只。汇报比较各自在自身池内的预测。树模型每月重新筛选因子并拟合 60 棵深度上限为 3 的树，学习率 0.08。

## 如何运行

复现下游实验可以直接使用已提交的 CSV。若要重新生成，请先准备[本地数据](../data/README.zh-CN.md)，在仓库根目录使用 Python 3.11 运行以下命令，然后按顺序执行回归树 notebook 的单元格。

```sh
python -m pip install -r part1_return_model/requirements.txt
python -m jupyterlab part1_return_model/notebooks
```

[建模逻辑](logic_readme.md) · [下游实验](../docs/TREE_EXPERIMENT.md) · [历史对照 notebook](notebooks/Part1_Return_Model_Comparison.ipynb)
