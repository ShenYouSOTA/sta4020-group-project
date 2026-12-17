# STA4020 Group 4 Tree 报告收尾

## 1. 先排查复现问题

- [x] 按 `tree_analysis` 的 `1834e5d`、#3 的估计器改动和 `docs/barra/tree.patch` 重建隔离环境。Python 3.12.10 和 SciPy 1.15.1 下，Model A 的 `002352.SZ` 在 2020-05-31 的 88 期残差复现 SLSQP 失败。改用同一似然和约束下的可行起点重试后，该序列和完整回放均通过。`main` 测试 121 项、Tree 测试 125 项通过。
- [x] 核对 Part 3 通用协方差文件。本地 `artifacts/part2/P2_Covariance.csv` 与旧 FM 的 Model A 完全相同。Tree 回放须把新建的带标签 Model B 文件显式传给配置器，并核对 10% 目标上限。
- [x] 用 120 股数据复现 broad Barra 最新月构建对次月输入的依赖。去掉次月后，当期暴露和截至当期的因子收益相同。Tree 历史回放最后决策月为 2024 年 7 月，8 月实现数据覆盖了事后因子归因。
- [x] 核对 116 个月、50 股、五种配置器的多头、满仓、10% 上限和可交易性。比对了 `1/N`、Tree Top-25、风险校准、成本和换手实验。此次 Linux 回放与 #3 汇总有小幅数值差异，报告使用 `tree-report-aligned` 实测结果。新版 broad Barra 的匹配 QLIKE 仍是全期 5/5、后半段 3/5。

## 2. 用同一批 Tree 结果补齐报告

- [x] 保留队友的预期收益章节、原生公式和 Figure 1。明确 Part 1 的月末成交、20 bp/边与 Part 4 的次月首日收盘成交、10 bp/边。
- [x] 更新引言的 MVO CAGR、Sharpe、最大回撤、ES 和配对区间。
- [x] 完成 §3 动态 broad Barra 和同权重风险校准、§4 五个配置器与换手敏感性、§5 扣费后结果和归因、§6 结论与局限。
- [x] 核对 Word 内六节、约 2,808 词、各部分作者和原图公式。净值图、主表及运行参数来自同一次 Tree 回放。

报告终稿为 [STA4020_Group4_Report.docx](STA4020_Group4_Report.docx) 与 [STA4020_Group4_Report.pdf](STA4020_Group4_Report.pdf)（原版原型已归档为 [report-prototype.docx](report-prototype.docx)）。本地 [回放参数与校验值](../part4_evaluation/reports/tree-report-aligned/report_replay_provenance.json) 记录了分支基准、依赖版本和风险矩阵哈希，同目录保留 GARCH 补丁、表格和净值图。

## 后续代码对齐

- [x] 将 broad Barra 的当期预测和事后因子归因分开。默认构建只读取截至决策月的输入，FM 与 Tree 完整评估显式请求末期实现因子收益。回归测试覆盖缺少次月收益的预测入口，以及缺少次月市值和风格暴露的事后归因入口。
- [x] 独立 Part 3 示例显式传入带标签的协方差、10% 单股目标上限和无风险利率。真实 FM 与 Tree 数据均通过最后决策月的检查，两种风险模式生成的协方差逐字节相同，五个配置器均满足预算、权重上限和资格掩码。`main` 测试 122 项、Tree 测试 126 项通过。
