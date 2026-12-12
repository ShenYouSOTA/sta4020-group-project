# Part 4 回测审计

## 2026-12-12 修正状态

下文保留早期同收盘版本的审计记录。当前 [final-reviewed](../part4_evaluation/reports/final-reviewed/REPORT.md) 在次月首个交易日收盘模拟成交，缺价时冻结持仓。冻结仓位先占用资金，可交易目标只在资金不足时缩放。新结果以期初净值 1 计算回撤，风险校准使用同期限的固定目标组合，收益账本报告成交前后贡献。MVO 最大冻结比例 68.5% 出现在 2020-02-03。主表固定原 FM，财报扩展只以早期 56 个月决定是否晋级，再在后续 60 个月评估。供应商历史版本、竞价截止前的数据可用性和订单容量仍无法从现有数据核实。[实验协议](FINAL_EXPERIMENT_DESIGN.md)

## 开源框架与验证资料

- **决策与成交时点。** Backtrader 默认市价单在下一根 bar 开盘成交，策略读到的已收盘 bar 已经结束。LEAN 按事件时间交付数据，收盘竞价单须在适用的截止时间前提交，实际成交价格在收盘后才能确认。对本项目而言，月末收盘成交要求在下单截止时点前冻结预测、协方差、交易资格和订单规模。若采用次日收盘成交，应按实际成交端点重算持有期收益。[Backtrader 订单执行](https://www.backtrader.com/docu/order-creation-execution/order-creation-execution/#order-execution-logic) · [LEAN 事件流](https://www.quantconnect.com/docs/v2/writing-algorithms/key-concepts/algorithm-engine#05-Batch-vs-Stream-Analysis) · [LEAN 收盘竞价单](https://www.quantconnect.com/docs/v2/writing-algorithms/trading-and-orders/order-types/market-on-close-orders)
- **数据可用性与成交资格。** LEAN 提醒在财报发布日期及修订实际可见时才使用相应数值。固定滞后能降低风险，历史版本仍需核实。其成交模型也明确处理过时报价及等待新 bar 的情形。应用到本项目时，应将下单时可见的资格与成交时确认的报价、停牌和其他约束分别记录。停牌持仓可继续估值，估值记录本身不足以证明能成交。[LEAN 研究指南](https://www.quantconnect.com/docs/v2/writing-algorithms/key-concepts/research-guide#07-Look-ahead-Bias) · [LEAN 成交模型](https://www.quantconnect.com/docs/v2/writing-algorithms/reality-modeling/trade-fills/key-concepts#06-Stale-Fills)
- **用截断重跑检测前视。** Freqtrade 的 `lookahead-analysis` 将全量基准结果和切片重跑结果逐列比较。可借鉴为月度数据的前缀测试，在保持历史和种子一致的前提下截掉决策截止时点后的数据，再比较该月的特征、预测、协方差、目标权重和成交。结果一致只能验证覆盖到的代码路径，无法追溯一个历史文件在当时是否含有同一版本的值。[Freqtrade 前视检查](https://www.freqtrade.io/en/stable/lookahead-analysis/#how-does-the-command-work)
- **模型选择与评估。** Simonian 将训练、调参和最终测试置于各自的数据范围内，时间序列测试保留先后顺序。对本项目而言，即使每月预测都只用已成熟的标签，用整段业绩决定最终模型也会使这段业绩参与选择。独立评估可使用更晚、完全冻结的留出期，或按时间滚动地仅依据各起点以前的数据执行同一选择规则。[Investment Model Validation，第 2–3 章](https://rpc.cfainstitute.org/sites/default/files/-/media/documents/article/rf-brief/investment-model-validation.pdf#page=15)

## 本地核查

审计覆盖最终 FM → B 协方差 → 目标权重 → Part 4 冻结停牌回测，以及影响最终结果的模型选择。最终产物包含 50 只股票和 116 个实现月份，从 2015 年 1 月至 2024 年 8 月。

1. **确认存在同收盘前视。** FM 的信号使用倒数第二个交易日的收盘，训练标签最晚到上月。B 协方差却使用实现到本月末的因子和个股残差收益，以及本月末风格暴露。样本协方差和 Ledoit–Wolf 同样使用到本月的收益。最终流程用这些协方差计算权重，并按当月收盘完成换仓，计入下月的整段收盘到收盘收益。协方差所需的完整收盘数据在同一收盘的下单截止前无法得到。Black–Litterman 还读取当月完整的复利无风险收益，市值先验敏感性读取同月末市值，两者也需审计可用时点。月底停牌和黑名单目前直接用于优化，供应商文件提供日期，无法据此确认它们在下单截止前已可用。当天的实际成交限制可在执行环节使用，权重决策应只取截止前已知的资格。当前执行把冻结持仓以外的资金一次性重分配，也隐含能在同一收盘按比例调整其余订单。[Part 1 特征](../src/sta4020_project/part1/features.py#L109) · [FM 训练截止](../src/sta4020_project/part1/forecasts.py#L139) · [B 协方差](../src/sta4020_project/part2/broad_risk.py#L112) · [样本协方差](../src/sta4020_project/part2/risk.py#L17) · [最终流程输入](../src/sta4020_project/pipeline/final.py#L123) · [换仓求解](../src/sta4020_project/part4/backtest.py#L48)

2. **确认存在无报价建仓。** 2021-10-29 是该月实际最后交易日，`300354.SZ` 的收盘报价缺失。供应商标记仍允许买入，Black–Litterman 从零建仓至 4.17%，GMV 由漂移后的 1.07% 加仓至 6.93%。11 月的供应商收益为 34.49%，精确等于 11 月收盘价相对 10 月 28 日最后有效报价的涨幅。因此这笔新买入还计入了从旧报价开始的变动。另查到 `300330.SZ` 在 2023 年 5 月最后有效报价为 5 月 23 日，代码到 5 月末按估值代理强制清理。六条最终路径在 4 月末和 5 月末都对该股持仓为零，该强制处理未影响这六条路径的 5 月换仓。估值、正常成交和退市结算应分别记录。[交易资格与停牌](../src/sta4020_project/shared/tradability.py#L39) · [退市处理约定](FINAL_EXPERIMENT_DESIGN.md#final-experiment-design)

3. **Part 4 的已验证路径没有把下月收益用于当期成交。** 虽然循环先读取下月收益，换仓计算只使用目标、前期漂移仓位、当期停牌和费率。对最终六条路径，在第 1、24、60、83、106、115 个起点截断，成交权重和已实现收益均与长跑对应前缀一致。把每个截点起点对应的实现月及之后的所有收益改为 40%，截至该起点的成交权重也保持一致。测试固定了权重和标记，因此覆盖 Part 4 的路径依赖，尚未覆盖上游特征、协方差、权重生成及供应商历史版本。通用日期映射仍允许缺月时跳到下一个可用月份，最终流程已检查自己用的是准确次月。[执行循环](../src/sta4020_project/part4/backtest.py#L89) · [通用日期映射](../src/sta4020_project/shared/contracts.py#L211) · [最终日历校验](../src/sta4020_project/pipeline/final.py#L53)

4. **逐月预测样本外，最终模型选择使用了整个评估期。** 采用扩展模型的条件包括完整 116 个月的配对 IC 和净 MVO Sharpe，同一期间随后用于报告最终模型。历史产物保留了原 FM。固定 50 股票池是在首个 OOS 月之前按初始 FM 预测选出，且包含后来退市的股票；这个构造本身没有显示按期末存活状态筛股的证据。1/N 的结论适用于该预选股票池，供应商原始股票覆盖和财务字段修订历史仍待验证。扩展模型把会计字段滞后一个月，B 仍使用当月描述符，两个路径都无法凭现有文件排除历史重述回填。[模型选择](../src/sta4020_project/pipeline/final.py#L226) · [初始池选择](../part1_return_model/notebooks/Part1_Return_Model.ipynb#L532) · [供应商字段限制](ADDITION_DATA_ASSESSMENT.md#7-limitations)

## 两个敏感性对照

用现有 FM、B 协方差及供应商数据，在共同的 115 个月重建 Part 3 权重并调用 Part 4。第一期因缺前月 B 产物而从三组同时剔除，三组均从现金起步，维持 10% 目标上限和单边 10 bp。第二组只用上一月 B 矩阵替换当前矩阵。第三组只把无有效收盘价的股票加到冻结掩码并移出优化和 1/N 资格，保留原退市结算约定。结果是年化净 Sharpe。

| 策略 | 原设定 | 仅滞后协方差 | 仅过滤缺价 |
| --- | ---: | ---: | ---: |
| MVO | 0.3820 | 0.4177 | 0.3820 |
| Black–Litterman | 0.2853 | 0.3000 | 0.2829 |
| GMV | 0.2009 | 0.2124 | 0.1974 |
| 最大分散 | 0.0279 | 0.0344 | 0.0279 |
| 风险平价 | 0.2735 | 0.2772 | 0.2735 |
| 1/N | 0.2818 | 0.2818 | 0.2819 |

时点修正的净效应可以为正或负。协方差滞后对照保留了当前无风险输入和供应商标记，只度量协方差替换的影响。报价过滤对照用缺价事实隔离异常成交，未模拟下一次实际可成交的价格和时点。

## 修正优先级

- 保留月末收盘成交时，使用倒数第二个交易日或其他明确的订单截止时点前可取得的协方差、无风险输入和市值，分别保存数据可用时间、决策时间及成交时间。当月底才有完整输入时，可改用下一次可成交时点，并从该时点重算持有收益。策略和 1/N 采用同一成交规则。
- 缺有效报价时禁止成交，将冻结仓位、未成交订单和现金余量显式记录。退市单独记录末次有效报价、结算日及回收金额或估值假设。
- 把截断测试延伸到原始数据 → 特征 → 预测 → 协方差 → 权重 → 成交，并加入同时点输入、缺月和缺价案例。将策略选择与最后的评估期按时间分开。
