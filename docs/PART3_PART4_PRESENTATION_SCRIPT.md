# Part 3 & Part 4 Presentation Script & Q&A Simulation (Bilingual / 中英双语)

> **Target deck:** `docs/deliverables/Final_Slides.pdf` (Slides 5–10, bound to reproducible run `final-reviewed`)
> **Total group time budget:** 10 minutes **including Q&A** (~7.5–8.0 min talk + 2.0–2.5 min Q&A)
> **Your speaking budget (Part 3 + Part 4):** **3 min 15 sec** for Slides 5–8 (or **3 min 45 sec** if you also deliver Slide 9).
> **Delivery rule:** Never read every cell in a table. For each slide, land **1 headline claim + 2 anchor numbers + 1 critical insight**.

---

## 0. Pacing & Slide-Turn Map / 节奏与翻页总览

| Slide | Topic | Target Time | Click Trigger / 翻页口令 |
| :--- | :--- | ---: | :--- |
| Transition → **Slide 5** | Part 3: Portfolio Construction | 0:45 | Right after Part 2 finishes Model B |
| **Slide 5 → Slide 6** | OOS Performance vs. 1/N | 0:50 | *"…let's see how these five allocators actually perform out of sample."* |
| **Slide 6 → Slide 7** | Regimes, Tail Risk & Frictions | 0:45 | *"…full-sample averages hide regime swings and left-tail shocks."* |
| **Slide 7 → Slide 8** | Attribution, Costs & Turnover | 0:55 | *"…to understand why strategies diverged, we open the return and cost ledger."* |
| **Slide 8 → Slide 9** | Conclusion (if you wrap up) | 0:30 | *"…let me wrap up with what this means for statistical modeling in finance."* |
| **Slide 9 → Slide 10** | Q&A Handoff | 0:05 | *"…we're happy to take your questions."* |

---

## 1. Verbatim Script with Slide Turns / 逐字稿与翻页提示

### Transition into Slide 5 / 从 Part 2 衔接切入 Slide 5

> **[ACTION]** Take over from Part 2 speaker. **`[CLICK → SLIDE 5]`**

**English (0:45):**
> Thank you. Now that we have the FM expected returns and Barra Model B covariance, my part asks two practical questions: how do we turn noisy forecasts into constrained A-share portfolios, and do they survive real trading frictions out of sample?
>
> **[POINT → Left card]** On Slide 5, our five allocators span a clear conviction spectrum. MVO trusts FM return forecasts directly at risk aversion $\lambda = 5$. Black–Litterman shrinks those views toward a uniform equilibrium prior—keeping the same original covariance $\hat{\Sigma}_t$ across all allocators so differences isolate mean shrinkage rather than a $\tau$-scaled predictive covariance. GMV, Max Diversification, and Risk Parity ignore return forecasts completely and rely only on risk.
>
> All five share the same A-share feasible set: long-only, fully invested, a **10% single-name cap**, and month-end tradability filters. Crucially, targets are frozen at month-end `t`, while fills happen at **month `t+1`'s first trading close** with 10 basis points per side—eliminating same-close look-ahead.
>
> **[POINT → Right table & bottom card]** On the right, varying $\lambda$ from 2 to 10 smoothly trades return for stability, and a uniform BL prior beats market-cap weights in this sample. We also add a **Top-25 equal-weight** FM ranking reference—not a strict covariance ablation, since it also changes breadth and concentration, but a practical bar to test what optimization adds beyond simple ranking.
>
> **`[CLICK → SLIDE 6]`** Let's see how these allocators perform out of sample.

**中文版（0:45）：**
> 谢谢。拿到 Part 1 的 FM 预期收益和 Part 2 的 Barra Model B 协方差之后，我负责的 Part 3 和 Part 4 回答两个核心问题：如何把有噪声的预测转化为满足 A 股约束的组合，以及它们在真实交易摩擦下的样本外表现如何？
>
> **[指向 → 左侧卡片]** 在第 5 页，五个优化器代表了不同的信号置信度光谱：MVO（$\lambda=5$）完全信任 FM 预测；Black–Litterman 将 FM 观点向等权均衡先验收缩，并在优化中沿用原始协方差 $\hat{\Sigma}_t$，确保各策略使用同一风险输入、聚焦均值收缩效应；GMV、MaxDiv 和 Risk Parity 则完全放弃均值估计，只依赖协方差矩阵。
>
> 五个策略共享同一 A 股可行域：纯多头、满仓、**单股 10% 上限**、剔除月末停牌与黑名单；并且**月末冻结目标、次月首个交易日收盘才模拟成交**（单边 10 bp），彻底消除同收盘前视偏差。
>
> **[指向 → 右侧敏感性表与卡片]** 右侧敏感性显示，$\lambda$ 从 2 调到 10 单调权衡收益与风险，且 Uniform 先验在样本内优于市值先验。我们还加入了 **FM Top-25 等权**作为参照——它同时改变了持股数、集中度与是否使用预测幅度，并非严格的单变量消融，但能直观检验优化相对简单排序的价值。
>
> **`[翻页 → SLIDE 6]`** 下面来看样本外实证结果。

---

### Slide 6 · Empirical Results: Performance vs. 1/N Benchmark

> **[TIMING]** 0:50

**English (0:50):**
> **[POINT → Left table & wealth curve]** Across 116 realized months from January 2015 to August 2024, MVO leads on point estimates: **11.0% net CAGR**, **0.406 Sharpe**, and **0.211 Calmar**, versus **7.9%**, **0.331**, and **0.155** for the eligible 1/N benchmark.
>
> **[PAUSE · POINT → Bottom-left card]** However, statistical humility is essential here. Because monthly A-share returns are heavy-tailed and serially dependent, we use a **6-month paired circular block bootstrap**. The 95% confidence interval for MVO's Sharpe gap over 1/N is **[−0.123, +0.268]**—squarely spanning zero. So we cannot claim MVO statistically beats 1/N.
>
> **[POINT → Bottom-right card]** Even more telling is the same-signal check: **FM Top-25 equal weight** delivers a **0.460 Sharpe**—beating 1/N by **+0.129** with a strictly positive 95% interval **[+0.037, +0.233]**, while its gap against MVO spans zero **[−0.104, +0.228]**. In this 50-stock sample, simple FM ranking has positive evidence against 1/N, whereas MVO's incremental value over simple ranking remains uncertain.
>
> **`[CLICK → SLIDE 7]`** Of course, full-sample averages hide sharp regime swings and left-tail shocks.

**中文版（0:50）：**
> **[指向 → 左侧绩效表与净值曲线]** 在 2015 年 1 月至 2024 年 8 月共 116 个实现月里，MVO 点估计领先：净年化收益 **11.0%**、Sharpe **0.406**、Calmar **0.211**，均高于 1/N 基准的 **7.9%**、**0.331** 和 **0.155**。
>
> **[停顿 · 指向 → 左下卡片]** 但这里必须保持统计上的克制。由于 A 股月度收益存在厚尾和波动聚集，我们采用 **6 个月配对循环块自助法**。MVO 相对 1/N 的 Sharpe 差 95% 区间为 **[−0.123, +0.268]**，明显跨零，因此不能宣称 MVO 统计显著战胜 1/N。
>
> **[指向 → 右下卡片]** 更有启发性的是同信号参照：**FM Top-25 等权**拿到了 **0.460** 的 Sharpe，相对 1/N 领先 **+0.129** 且 95% 区间 **[+0.037, +0.233]** 严格为正；而它与 MVO 的差值区间为 **[−0.104, +0.228]**。这说明在这 50 股样本内，简单排序本身相对 1/N 有正向证据，但 MVO 相对简单排序的增量价值仍不确定。
>
> **`[翻页 → SLIDE 7]`** 当然，全样本均值掩盖了剧烈的风格周期切换和极端左尾冲击。

---

### Slide 7 · Empirical Results: Regimes, Tail Risk & Market Frictions

> **[TIMING]** 0:45

**English (0:45):**
> **[POINT → Left rolling Sharpe chart]** On Slide 7, the rolling 24-month Sharpe chart shows how regime-dependent performance is. MVO built most of its lead during **2021–2022** (+56.9% vs. +22.8% for 1/N), yet suffered heavily in the **2018 de-risking** (−38.3%) and **2023–2024** (−28.7% vs. −14.5% for 1/N).
>
> **[POINT → Bottom-right card]** Second, volatility alone understates downside risk. MVO's monthly **95% Historical Expected Shortfall is 19.7%**, with a worst single-month loss of **30.8%**—similar in magnitude across all allocators.
>
> Third, market halts are first-order in China A-shares. On **February 3, 2020**—the post-COVID limit-down session—**68.5%** of MVO's portfolio was frozen and untradable. Carrying frozen and drifted shares pushed MVO's maximum executed single-stock weight to **15.3%**, well above the 10% target cap.
>
> **`[CLICK → SLIDE 8]`** To see *why* these allocators diverged—and what costs do to them—let's open the attribution ledger.

**中文版（0:45）：**
> **[指向 → 左侧滚动 Sharpe 图]** 第 7 页的 24 个月滚动 Sharpe 清楚展示了周期依赖性：MVO 的领先主要来自 **2021–2022 年**（累计 +56.9% vs 1/N 的 +22.8%），但在 **2018 年去杠杆**（−38.3%）和 **2023–2024 年**（−28.7% vs 1/N 的 −14.5%）同样大幅回撤。
>
> **[指向 → 右下卡片]** 其次，仅看波动率会低估左尾风险：MVO 的月度 **95% 历史 ES 高达 19.7%**，最差单月亏损 **30.8%**，而且六条策略的极端左尾损失量级非常接近。
>
> 第三，停牌和跌停摩擦在 A 股是一阶问题。**2020 年 2 月 3 日**疫情开市跌停潮中，MVO 高达 **68.5%** 的仓位被冻结无法调仓；冻结与价格漂移使实际执行的最大单股权重达到 **15.3%**，显著突破 10% 目标上限。
>
> **`[翻页 → SLIDE 8]`** 接下来我们拆开收益、风险和成本账本，看清不同优化器拉开差距的真正原因。

---

### Slide 8 · Critical Analysis: Attribution, Costs & Turnover

> **[TIMING]** 0:55

**English (0:55):**
> **[POINT → Left card]** Slide 8 breaks down three mechanisms.
>
> First, **return attribution**: MVO's **+3.9 pp** annualized gross active return came after the fill (+4.9 pp post-trade vs. −1.0 pp pre-trade), driven by a **+7.8 pp** ex-ante FM tilt. In contrast, **Max Diversification** loaded *against* FM forecasts (−5.0 pp tilt) and significantly underperformed 1/N, with a 95% Sharpe interval of **[−0.585, −0.076]**.
>
> Second, **risk decomposition**: why did Risk Parity track 1/N within **0.79%** tracking error? Although SLSQP equalized stock-level volatility contributions, common factors explain **97.7%** of Risk Parity's modeled variance (and **93.8%** of MVO's). Just as Lecture 10 warns, **asset-level risk parity does not diversify systematic factor risk or tail losses**.
>
> **[POINT → Right table & bottom card]** Third, **implementation cost**: MVO's annualized two-way turnover is **7.90x**. As one-way costs rise from 0 to **50 basis points**, MVO's Sharpe drops from **0.428 to 0.318**, erasing its entire edge over 1/N. Adding a fixed **L1 turnover penalty ($c = 0.001$)** directly inside MVO cuts annual traded notional by **22%**—from **7.90x to 6.16x**—while maintaining net Sharpe at **0.409**.
>
> **`[CLICK → SLIDE 9]`** *(If wrapping up)* Let me conclude with four takeaways. *(Or hand off to teammate for Slide 9.)*

**中文版（0:55）：**
> **[指向 → 左侧卡片]** 第 8 页揭示了三个核心机制。
>
> 第一，**收益归因**：MVO 年化 **+3.9 pp** 的毛超额收益主要在成交后兑现（成交后 +4.9 pp、成交前 −1.0 pp），源于事前 **+7.8 pp** 的 FM 预测倾斜。相反，**最大分散化（MaxDiv）**反向押注了 FM 信号（−5.0 pp），导致 Sharpe 显著跑输 1/N（95% 区间 **[−0.585, −0.076]**）。
>
> 第二，**风险分解**：为什么 Risk Parity 几乎紧贴 1/N（跟踪误差仅 **0.79%**）？虽然优化器精确实现了个股等波动风险贡献，但共同因子占了 Risk Parity **97.7%** 的方差（MVO 也占 **93.8%**）——正如 L10 课程强调的，**个股层面的风险平价无法分散系统性因子风险，也降不了左尾 ES**。
>
> **[指向 → 右侧成本表与卡片]** 第三，**成本与换手控制**：MVO 年化双边换手高达 **7.90x**，当单边成本升至 **50 bp** 时，MVO 的 Sharpe 从 **0.428 跌至 0.318**，相对 1/N 的优势被完全抹平。在 MVO 目标函数中直接加入 **L1 换手惩罚（$c=0.001$）** 后，年化换手率下降 **22%**（从 **7.90x 降至 6.16x**），净 Sharpe 仍保持在 **0.409**。
>
> **`[翻页 → SLIDE 9]`** *(如由你收尾)* 最后我用四点结论收束汇报。*(或交棒给队友讲第 9 页。)*

---

### Slide 9 & 10 · Conclusion & Q&A Handoff (Optional / 若由你收尾，0:30)

**English (0:30):**
> To conclude: first, cross-sectional FM regularization beats historical mean extrapolation. Second, align allocator complexity with signal-to-noise—simple Top-25 ranking matched or exceeded MVO on point estimates, and the Sharpe gap remains uncertain. Third, delayed fills, frozen shares, and transaction costs are first-order, and an L1 turnover penalty directly curbs trading drag. Finally, we stay transparent about limits—a preselected 50-stock pool, missing vendor industry codes and release timestamps, and expanding static risk forecasts.
>
> **`[CLICK → SLIDE 10]`** Thank you for listening—we're ready for your questions.

**中文版（0:30）：**
> 总结四点启示：第一，横截面正则化预测优于历史均值外推；第二，优化器复杂度必须匹配信噪比——简单 Top-25 排序点估计不输 MVO，优化增量尚不确定；第三，延后成交、停牌冻结与交易成本是一阶因素，L1 换手惩罚能有效压缩换手；第四，我们对局限保持透明——固定 50 股池、缺少供应商行业分类与发布时间戳、以及扩展窗静态波动预测。
>
> **`[翻页 → SLIDE 10]`** 感谢各位老师同学，欢迎提问！

---

## 2. Q&A Simulation / 高频教授问答模拟（中英双语）

### Q1. Why didn't your Black–Litterman implementation use the posterior predictive covariance $\Sigma + M$ from Lecture 11?
**为什么你们的 Black–Litterman 没有使用 L11 课件里的后验预测协方差 $\Sigma + M$？**

- **English (20s):**
  > Great question. In `Part3.py`, we set absolute views $P = I$ with $\Omega = 2\tau\operatorname{diag}(\hat{\Sigma}_t)$ so $\tau$ cancels from the posterior mean, and we intentionally kept the original $\hat{\Sigma}_t$ in the MVO step. That convention keeps the covariance input identical across all five allocators, so performance differences isolate mean shrinkage rather than an extra $\tau$-dependent covariance scaling. We explicitly disclose this convention difference from $\Sigma + M$ in Section 4 of the report.
- **中文（20 秒）：**
  > 很好的问题。我们在 `Part3.py` 中设 $P=I$、$\Omega = 2\tau\operatorname{diag}(\hat{\Sigma}_t)$ 使 $\tau$ 从后验均值中约去，并在优化中沿用原始 $\hat{\Sigma}_t$。这样做的目的是让五个优化器共享完全一致的协方差输入，从而把差异纯粹聚焦在均值收缩上，避免引入额外的 $\tau$ 尺度参数。我们在报告第 4 节已明确披露这与 L11 $\Sigma + M$ 约定的差异。

---

### Q2. Risk Parity has a 0.79% tracking error to 1/N and almost identical ES (20.2%). Did SLSQP fail to converge?
**Risk Parity 对 1/N 的跟踪误差只有 0.79%，ES 也几乎一样（20.2%），是不是优化器没收敛？**

- **English (20s):**
  > We verified convergence numerically: across all 116 months, the maximum deviation of relative risk contribution from $1/N$ is below $10^{-6}$. The economic reason is in our risk decomposition: common factors account for **97.7%** of Risk Parity's modeled variance in this 50-stock A-share pool. Because stocks share a dominant market factor with comparable betas, equalizing *asset-level* volatility contributions produces near-equal weights and cannot diversify systematic factor risk or left-tail losses—exactly the Lecture 10 warning.
- **中文（20 秒）：**
  > 我们做过数值核验，116 个月里个股相对风险贡献偏离 $1/N$ 的最大误差不到 $10^{-6}$，优化器完全收敛。真正的经济学原因在风险分解表里：在这 50 只 A 股中，共同因子占了 Risk Parity **97.7%** 的方差。由于大家共享主导市场因子，按个股等波动风险贡献自然会接近等权，且无法分散系统性因子风险或左尾 ES——这正好印证了 L10 课上的核心结论。

---

### Q3. Top-25 Equal Weight got a higher Sharpe (0.460) than MVO (0.406). Does that mean Part 3 optimization was useless?
**Top-25 等权的 Sharpe（0.460）比 MVO（0.406）还高，那是不是说明 Part 3 的优化白做了？**

- **English (25s):**
  > Not useless—rather, that finding is one of our main critical insights. First, Top-25 vs. MVO has a 95% Sharpe-gap interval of **[−0.104, +0.228]**, which spans zero, and Top-25 simultaneously changes breadth (25 vs. ~18 stocks), concentration (4% vs. 10% cap), and discards forecast magnitudes, so it isn't a pure ablation. Second, Top-25 *does* beat 1/N significantly (**+0.129**, 95% CI **[+0.037, +0.233]**), which aligns directly with Lecture 2 (DeMiguel et al.): when expected return estimates are noisy, simple rank-based rules capture the cross-sectional signal robustly while aggressive MVO can overfit estimation error and pay higher turnover (7.90x vs. 6.26x).
- **中文（25 秒）：**
  > 不是白做，这恰恰是我们批判性分析的核心价值。第一，Top-25 相对 MVO 的 Sharpe 差 95% 区间为 **[−0.104, +0.228]**（跨零），且两者同时改变了持股数（25 vs 约 18 只）、单股上限（4% vs 10%）以及是否用预测幅度，不能说谁严格支配谁。第二，Top-25 相对 1/N 显著为正（**+0.129**，95% 区间 **[+0.037, +0.233]**），完美印证了 L2 的教训：在均值估计噪声较大时，低复杂度排序规则更稳健，而激进 MVO 容易放大估计误差并承担更高换手（7.90x vs 6.26x）。

---

### Q4. You freeze target weights at month-end `t`, but size trades at `t+1`'s closing price. Isn't that a subtle close-auction look-ahead?
**你们在月末 `t` 冻结目标权重，但到次月首个交易日 `t+1` 收盘才按收盘价反推成交量，这不算隐含知道当天收盘价吗？**

- **English (20s):**
  > That is a sharp point. Sizing fills from `t+1` closing prices is indeed a close-auction approximation compared to fixing share counts before the auction. We ran a sensitivity replay locking intended share counts at the decision close (allowing only downward scaling on execution day): MVO and 1/N Sharpe shift slightly from **0.406 / 0.331** to **0.397 / 0.323**, leaving the gap and zero-spanning CI unchanged. We explicitly disclose this approximation in the report's Practical Limits.
- **中文（20 秒）：**
  > 非常敏锐。按 `t+1` 收盘价对齐目标权重确实是一种收盘竞价近似。我们专门做过敏感性回放：如果在决策月末就锁死拟交易股数（成交日只允许因资金/停牌减量），MVO 和 1/N 的 Sharpe 仅从 **0.406 / 0.331** 微调为 **0.397 / 0.323**，差值与跨零结论完全不变。我们也在报告局限性中明确披露了这一近似。

---

### Q5. Why use Circular Block Bootstrap instead of Memmel's z-test, and did you adjust for multiple testing?
**为什么用循环块自助法而不是 Memmel z 检验？你们做多重检验校正了吗？**

- **English (20s):**
  > Memmel's test assumes i.i.d. normal returns, whereas our portfolios show strong volatility clustering (Ljung–Box $Q(6)\ p < 0.001$) and ~20% monthly 95% ES. A paired circular block bootstrap preserves both serial dependence and cross-strategy correlation; we use 6-month blocks as main and check 3- and 12-month sensitivity. Regarding multiple testing, all reported intervals are pointwise—and since MVO vs. 1/N already spans zero before any family-wise adjustment, adjusting would only strengthen our conservative conclusion.
- **中文（20 秒）：**
  > Memmel 检验假设收益 i.i.d. 正态，但我们的组合存在显著波动聚集（$Q(6)\ p < 0.001$）和约 20% 的月度 95% ES。配对循环块自助法同时保留了序列相关和策略间同期相关性，我们以 6 个月为主块长并做了 3/12 个月敏感性。关于多重检验，报告已注明所有区间为逐策略 pointwise；而且 MVO 相对 1/N 在未校正前就已经跨零，做多重校正只会进一步支持我们保守的结论。

---

### Q6. Model B passes Mincer–Zarnowitz calibration on 1/N ($p = 0.144$), so why did you criticize its calibration?
**Model B 在 1/N 上通过了 MZ 检验（$p=0.144$），为什么你们还批评它的校准？**

- **English (20s):**
  > As Lecture 7 emphasizes, testing calibration only on 1/N can be misleading because optimizers actively hunt for directions with understated predicted risk. When we check Model B on the optimized portfolios, it rejects the MZ joint test at the 1% level on GMV ($p = 0.005$), BL ($p = 0.009$), and MaxDiv ($p < 0.001$), and its expanding window retains past crash volatility, leaving strong $Q(6)$ clustering. Moving to EWMA/GARCH dynamic factor volatility is our top Part 2 upgrade.
- **中文（20 秒）：**
  > 正如 L7 强调的，只看 1/N 容易高估风险模型校准质量，因为优化器会专门押注被低估风险的方向。查验优化组合后发现，Model B 在 GMV（$p=0.005$）、BL（$p=0.009$）和 MaxDiv（$p<0.001$）上均在 1% 水平拒绝 MZ 联合检验，且扩展窗锁死了历史高波期、残留显著 $Q(6)$ 聚集。引入 EWMA/GARCH 动态因子波动是后续最直接的改进方向。

---

### Q7. How did you handle `300330.SZ` delisting and the 2020-02-03 halt without biasing returns?
**你们怎么处理 `300330.SZ` 退市和 2020-02-03 大面积停牌，如何保证不扭曲收益？**

- **English (20s):**
  > Two safeguards. First, for `300330.SZ` (delisted May 2023), Part 2 freezes its pre-delisting specific variance and sets factor exposures to zero so optimizers never mistake zero post-delisting returns for a risk-free asset; Part 3 sets its target to zero, and Part 4 books any remaining exposure as a separate cash settlement outside market turnover. Second, on 2020-02-03, halted stocks stay frozen at existing shares, allowed targets are scaled only if they exceed remaining cash, and uninvested cash earns 0%.
- **中文（20 秒）：**
  > 两道防线：第一，对 2023 年 5 月退市的 `300330.SZ`，Part 2 冻结其退市前特质方差并将因子暴露置零（防止优化器把退市后零收益误当无风险资产），Part 3 目标权重强制为零，Part 4 将残余仓位记为独立现金结算、不计入市场换手。第二，对 2020-02-03 跌停/停牌股，模拟器冻结原有持仓，仅在剩余资金不足时按比例缩放可交易目标，未投资现金收益率为 0%。

---

### Q8. Why did the L1 turnover penalty ($c = 0.001$) cut turnover by 22% yet barely raise net Sharpe (0.406 → 0.409)?
**为什么 L1 换手惩罚（$c=0.001$）把换手降了 22%，净 Sharpe 却几乎没变（0.406 → 0.409）？**

- **English (15s):**
  > Because $c = 0.001$ exactly matches our 10 bp per-side fee rate: at 10 bp, saving 1.75x annual turnover saves ~17.5 bp/yr in fees, which roughly offsets the small gross alpha given up by trading more slowly—keeping net Sharpe steady at 0.409 (and slightly improving max drawdown and ES). At higher institutional costs like 30–50 bp, that 22% turnover reduction becomes much more valuable.
- **中文（15 秒）：**
  > 因为 $c=0.001$ 恰好对应单边 10 bp 费率：在 10 bp 下，每年省下 1.75x 换手大约节省 17.5 bp 费用，基本抵消了慢调仓放弃的一点毛 alpha，使净 Sharpe 维持在 0.409（同时最大回撤和 ES 略有改善）。如果面对 30–50 bp 的更高冲击成本，这 22% 的换手降幅就会转化为显著的净收益保护。
