#let final-dir = "../part4_evaluation/reports/" + sys.inputs.at("tag", default: "final-tail-evaluation") + "/"
#let tables = final-dir + "tables/"
#let selection = json(final-dir + "model_selection.json")
#let manifest = json(final-dir + "manifest.json")
#let delayed = manifest.at("execution", default: (:)).at("mode", default: "") == "next_month_close"
#let mvo = "Mean-Variance Optimization"
#let bl = "Black-Litterman"
#let gmv = "Global Minimum Variance"
#let maxdiv = "Maximum Diversification"
#let rp = "Risk Parity"
#let benchmark = "1/N"
#let models = (mvo, bl, rp, gmv, maxdiv, benchmark)
#let names = (
  "Mean-Variance Optimization": "Mean–variance (MVO)",
  "Global Minimum Variance": "Global Min. Variance",
  "Maximum Diversification": "Max. Diversification",
  "Risk Parity": "Risk Parity",
  "Black-Litterman": "Black–Litterman",
  "1/N": "1/N Benchmark",
)
#let short-names = (
  "Mean-Variance Optimization": "MVO",
  "Global Minimum Variance": "GMV",
  "Maximum Diversification": "Max. Div.",
  "Risk Parity": "Risk Parity",
  "Black-Litterman": "Black–Litterman",
  "1/N": "1/N",
)
#let group-members = "Junhan Fu (123090114) · Jingyue Wang (123020252) · Ming Gao (123090123)"
#let team = (
  ("Part 1", "Expected Return Model", "Junhan Fu (123090114) — Feature pipeline, IC/BY screening, FM ridge & tree models"),
  ("Part 2", "Covariance Model", "Jingyue Wang (123020252) — Barra-style 8-style broad-universe risk model & calibration"),
  ("Part 3", "Portfolio Construction", "Ming Gao (123090123) — Five constrained allocators, BL priors & turnover penalty"),
  ("Part 4", "Performance Evaluation", "Joint (J. Fu, J. Wang, M. Gao) — Delayed-close backtest, fat-tail ES, bootstrap & attribution"),
)
#let records-at(path) = {
  let rows = csv(path)
  rows.slice(1).map(row => {
    let result = (:)
    for (i, key) in rows.first().enumerate() {
      result.insert(key, row.at(i))
    }
    result
  })
}
#let records(path) = records-at(tables + path + ".csv")
#let find(rows, key, name) = rows.find(row => row.at(key) == name)
#let num(value, digits: 3) = str(calc.round(float(value), digits: digits))
#let pct(value, digits: 1) = num(float(value) * 100, digits: digits) + "%"
#let pp(value, digits: 1) = {
  let v = calc.round(float(value) * 100, digits: digits)
  (if v > 0 { "+" } else { "" }) + str(v) + " pp"
}
#let score(value) = num(value, digits: 3)
#let pvalue(value) = if float(value) < .001 { "<0.001" } else { score(value) }
#let metrics = records("performance_summary")
#let model-row(name) = find(metrics, "", name)
#let stat(row, key) = float(row.at(key))
#let tail-metrics = model-row(mvo).keys().contains("Monthly historical ES 95%")
#let tail-headers = if tail-metrics { ("ES 95%", "Worst mo.") } else { () }
#let tail-widths = if tail-metrics { (.85fr, .9fr) } else { () }
#let performance-headers = ("Strategy", "Net CAGR", "Ann. Vol.", "Sharpe", "Calmar", "Max DD", ..tail-headers, "Turnover")
#let performance-widths = (1.65fr, .85fr, .85fr, .75fr, .75fr, .85fr, ..tail-widths, .8fr)
#let performance-rows = models.map(model => {
  let row = model-row(model)
  let tail = if tail-metrics {
    (pct(row.at("Monthly historical ES 95%"), digits: 1), pct(row.at("Worst monthly loss"), digits: 1))
  } else { () }
  (names.at(model), pct(row.at("Annualized return")), pct(row.at("Annualized volatility")),
   score(row.at("Sharpe ratio")), score(row.at("Calmar ratio")), pct(row.at("Maximum drawdown")),
   ..tail, num(row.at("Annual turnover"), digits: 2) + "x")
})
#let slide-performance-rows = models.map(model => {
  let row = model-row(model)
  let tail = if tail-metrics {
    (pct(row.at("Monthly historical ES 95%"), digits: 1),)
  } else { () }
  (short-names.at(model), pct(row.at("Annualized return")), pct(row.at("Annualized volatility")),
   score(row.at("Sharpe ratio")), score(row.at("Calmar ratio")), pct(row.at("Maximum drawdown")),
   ..tail)
})
#let sharpe-ci(row, months) = {
  let suffix = " (" + str(months) + "m)"
  let low = row.at("Sharpe 95% CI low" + suffix, default: "")
  let high = row.at("Sharpe 95% CI high" + suffix, default: "")
  if low == "" or high == "" { "—" } else { "[" + score(low) + ", " + score(high) + "]" }
}
#let risk = records("risk_calibration")
#let cov-diag = records("covariance_diagnostics")
#let ret = records("return_forecasts")
#let risk-rows = ("Sample", "Ledoit–Wolf", "A", "B").map(method => {
  let row = risk.find(row => row.method == method and row.model == benchmark)
  let diag = find(cov-diag, "method", method)
  (method, diag.months_positive_definite + "/116", pct(row.predicted_vol), pct(row.realized_gross_vol),
   score(row.qlike), pvalue(row.mz_joint_p), pvalue(row.bias_p), pvalue(row.ljung_box_p))
})
#let return-rows = (
  ("historical", "72m Historical Mean"),
  ("fm", "11-Factor FM Ridge"),
  ("extended", "FM + 6 Lagged Acct."),
).map(pair => {
  let method = pair.at(0)
  let row = find(ret, "", method)
  let oos = records("forecast_portfolios").find(row => row.forecast == method and row.model == mvo)
  (pair.at(1), score(row.mean_rank_ic), score(row.icir), score(row.high_coverage_rank_ic),
   pct(oos.at("Annualized return")), score(oos.at("Sharpe ratio")),
   score(oos.at("Calmar ratio")), pct(oos.at("Maximum drawdown")))
})
#let grid-table(headers, widths, rows) = table(
  columns: widths,
  align: (x, y) => if x == 0 { left + horizon } else { right + horizon },
  inset: (x: 6pt, y: 5.5pt),
  fill: (x, y) => if y == 0 { rgb("#e7f0f3") } else if calc.even(y) { rgb("#f5f8fa") },
  stroke: (x: none, y: 0.45pt + rgb("#d6e0e6")),
  table.header(..headers.map(heading => strong(heading))),
  ..rows.flatten(),
)
#let text-table(headers, widths, rows) = table(
  columns: widths,
  align: left + horizon,
  inset: (x: 6pt, y: 5.5pt),
  fill: (x, y) => if y == 0 { rgb("#e7f0f3") } else if calc.even(y) { rgb("#f5f8fa") },
  stroke: (x: none, y: 0.45pt + rgb("#d6e0e6")),
  table.header(..headers.map(heading => strong(heading))),
  ..rows.flatten(),
)
