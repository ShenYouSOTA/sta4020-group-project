"""Command line entry point for the Part 4 evaluation."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from ..shared import contracts
from ..shared.contracts import Paths
from ..shared.execution_calendar import CloseExecution, load_close_execution
from ..shared.market_data import monthly_risk_free
from ..shared.tradability import load_eligibility, load_suspensions
from . import attribution as attribution_module
from . import report as report_module
from .backtest import DEFAULT_WINDOWS, ExecutionMode, benchmark_targets, run_models, subperiod_performance

BENCHMARK = "1/N"


def cost_sensitivity(panels: dict[str, pd.DataFrame], realised: pd.DataFrame,
                     mapping: pd.Series, levels, *, risk_free=0.0,
                     periods_per_year: int = 12, benchmark: str = BENCHMARK,
                     eligibility: pd.DataFrame | None = None,
                     suspensions: pd.DataFrame | None = None,
                     execution_mode: ExecutionMode | None = None,
                     close_execution: CloseExecution | None = None) -> pd.DataFrame:
    """Metrics for every model at every cost level, as a tidy long table."""
    rows = []
    for level in levels:
        results = run_models(
            panels, realised, mapping, cost_bps=level, benchmark=benchmark,
            eligibility=eligibility, suspensions=suspensions, execution_mode=execution_mode,
            close_execution=close_execution,
        )
        for name, result in results.items():
            values = result.metrics(risk_free=risk_free, periods_per_year=periods_per_year)
            rows.append({
                "cost_bps": float(level),
                "Model": name,
                "annualized_return": values["annualized_return"],
                "annualized_volatility": values["annualized_volatility"],
                "sharpe_ratio": values["sharpe_ratio"],
                "max_drawdown": values["max_drawdown"],
                "annual_turnover": values["annual_turnover"],
            })
    return pd.DataFrame(rows)


def evaluate(weights_path: Path, expected_path: Path, actual_path: Path, out_dir: Path, *,
             risk_free_path: Path | None = None, cost_bps: float = 0.0,
             make_figures: bool = True, windows: dict | None = None,
             cost_levels=None, weights_label: str | None = None,
             tradability_data: Path | None = None, freeze_suspensions: bool = False,
             per_side_cost: bool = False, next_month_close: bool = False,
             close_execution: CloseExecution | None = None) -> dict:
    """Run the full Part 4 evaluation and return the written paths."""
    out_dir = Path(out_dir)
    report_module.reject_finalized_report(out_dir)
    expected = contracts.read_wide(expected_path, label=Path(expected_path).name)
    actual = contracts.read_wide(actual_path, label="Actual_Returns")
    weights = contracts.read_weights(weights_path)

    if set(expected.columns) != set(actual.columns) or set(weights["Asset"]) != set(expected.columns):
        raise ValueError("Forecasts, realised returns and weights must use the same stock pool")
    assets = list(expected.columns)
    if len(assets) < contracts.MIN_ASSETS:
        raise ValueError(f"only {len(assets)} common assets; the brief requires at least 20")
    expected = expected[assets]
    actual = actual[assets]

    mapping = contracts.target_dates(expected.index, actual.index)
    panels = contracts.weights_to_wide(weights)
    eligibility = (load_eligibility(tradability_data, expected.index, assets)
                   if tradability_data is not None else None)
    for name, panel in panels.items():
        panel.drop(columns=[column for column in panel.columns if column not in assets],
                   inplace=True, errors="ignore")
        if not panel.index.equals(mapping.index):
            raise ValueError(f"{name}: weights must cover every forecast origin")
        if eligibility is not None and (panel.where(~eligibility).abs() > 1e-10).any().any():
            raise ValueError(f"{name}: nonzero weights on ineligible assets")

    if (freeze_suspensions or next_month_close) and tradability_data is None:
        raise ValueError("frozen execution requires tradability data")
    if next_month_close:
        if freeze_suspensions or per_side_cost:
            raise ValueError("select only one execution mode")
        execution_mode = ExecutionMode.NEXT_MONTH_CLOSE
        close_execution = close_execution or load_close_execution(tradability_data, expected.index, sorted(assets))
        execution_mapping = close_execution.dates["RealisationMonth"]
        if not execution_mapping.index.equals(mapping.index) or not execution_mapping.equals(mapping):
            raise ValueError("monthly returns must cover each next calendar month")
        suspensions = close_execution.blocked & ~close_execution.settlement
    elif freeze_suspensions:
        execution_mode = ExecutionMode.FROZEN_PER_SIDE
        suspensions = load_suspensions(tradability_data, expected.index, assets)
    elif per_side_cost:
        execution_mode = ExecutionMode.IMMEDIATE_PER_SIDE
        suspensions = None
    else:
        execution_mode = ExecutionMode.LEGACY_HALF_L1
        suspensions = None

    risk_free = monthly_risk_free(risk_free_path, mapping.values)
    results = run_models(
        panels, actual, mapping, cost_bps=cost_bps, benchmark=BENCHMARK,
        eligibility=eligibility, suspensions=suspensions, execution_mode=execution_mode,
        close_execution=close_execution,
    )

    attribution_tables = {}
    diagnostics = {}
    benchmark_panel = (benchmark_targets(expected.index, assets, eligibility)
                       if next_month_close else results[BENCHMARK].weights)
    for name in panels:
        panel = results[name].weights
        decomposition = attribution_module.decompose(
            panels[name] if next_month_close else panel,
            expected, actual, mapping, benchmark_weights=benchmark_panel,
            gross_returns=(results[name].gross_returns, results[BENCHMARK].gross_returns)
            if next_month_close else None,
            execution=(results[name].execution, results[BENCHMARK].execution)
            if next_month_close else None,
        )
        summary = attribution_module.summarise(decomposition)
        frame = pd.DataFrame([summary])
        frame.index = pd.Index([name], name="Model")
        attribution_tables[name] = frame
        diagnostics[name] = attribution_module.weight_diagnostics(
            panel, expected, mapping, realized_turnover=results[name].turnovers,
        )

    subperiods = {}
    for name, result in results.items():
        subperiods[name] = subperiod_performance(
            result, windows or DEFAULT_WINDOWS, risk_free=risk_free)

    realised_dates = pd.DatetimeIndex(mapping.to_numpy())
    execution_labels = {
        ExecutionMode.FROZEN_PER_SIDE: "frozen suspended holdings, per-side cash-funded cost",
        ExecutionMode.NEXT_MONTH_CLOSE: "next month's first trading close, per-side cash-funded cost",
        ExecutionMode.IMMEDIATE_PER_SIDE: "immediate targets, per-side cash-funded cost",
        ExecutionMode.LEGACY_HALF_L1: "immediate targets, half-L1 turnover cost after inception",
    }
    config = {
        "weights file": weights_label or _display_path(weights_path),
        "expected returns": _display_path(expected_path),
        "realised returns": _display_path(actual_path),
        "assets": len(assets),
        "origins": len(panels[list(panels)[0]].index) if panels else 0,
        "realised months": len(realised_dates),
        "transaction cost (bp, one-way)": cost_bps,
        "execution": execution_labels[execution_mode],
        "first realised month": str(realised_dates.min().date()),
        "last realised month": str(realised_dates.max().date()),
    }
    if tradability_data is not None:
        config["tradability data"] = _display_path(tradability_data)
    if next_month_close:
        config["realised returns"] = _display_path(tradability_data / "price.h5")
        config["monthly forecast labels"] = _display_path(actual_path)
        config["cash"] = "Uninvested cash earns zero. Missing closes are carried for valuation only."
        config["data availability"] = "Monthly inputs are assumed available before execution; publication timestamps are unavailable."
    sensitivity = None
    if cost_levels:
        sensitivity = cost_sensitivity(
            panels, actual, mapping, cost_levels, risk_free=risk_free,
            eligibility=eligibility, suspensions=suspensions, execution_mode=execution_mode,
            close_execution=close_execution,
        )
    written = report_module.write_report(
        results, BENCHMARK, out_dir, risk_free=risk_free, attribution_tables=attribution_tables,
        diagnostics=diagnostics, config=config, make_figures=make_figures,
        sensitivity=sensitivity)

    if execution_mode != ExecutionMode.LEGACY_HALF_L1:
        execution_rows = []
        frozen_mask = (
            suspensions
            if suspensions is not None
            else pd.DataFrame(False, index=expected.index, columns=assets)
        )
        for name, result in results.items():
            result.weights.to_csv(out_dir / "tables" / f"executed_{name.replace('/', '_')}.csv", index_label="Date")
            frozen = result.weights.where(frozen_mask, 0.0).sum(axis=1)
            execution_rows.append({
                "Model": name,
                "MonthsWithFrozenHoldings": int((frozen > 1e-10).sum()),
                "MaxFrozenWeight": frozen.max(),
                "MaxFrozenExecutionDate": (
                    str(close_execution.dates.loc[frozen.idxmax(), "ExecutionClose"].date())
                    if next_month_close and frozen.max() > 0 else ""
                ),
                "MaxExecutedWeight": result.weights.max().max(),
            })
        pd.DataFrame(execution_rows).to_csv(out_dir / "tables" / "execution.csv", index=False)
    if next_month_close:
        close_execution.dates.to_csv(out_dir / "tables" / "execution_calendar.csv", index_label="Date")
        pd.DataFrame({name: result.gross_returns for name, result in results.items()}).to_csv(
            out_dir / "tables" / "gross_returns.csv")
        for name, result in results.items():
            result.execution.to_csv(out_dir / "tables" / f"execution_{name.replace('/', '_')}.csv",
                                    index_label="Date")

    subperiod_dir = out_dir / "tables" / "subperiods"
    subperiod_dir.mkdir(parents=True, exist_ok=True)
    for name, frame in subperiods.items():
        slug = name.replace("/", "_").replace(" ", "_").lower()
        frame.to_csv(subperiod_dir / f"{slug}.csv")
    written["subperiods"] = str(subperiod_dir)
    return written


def _display_path(path) -> str:
    """Report a path relative to the repository root so the log is portable."""
    resolved = Path(path).resolve()
    try:
        return str(resolved.relative_to(Paths().root.resolve()))
    except ValueError:
        return str(resolved)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Part 4 out-of-sample evaluation")
    root = Paths().root
    parser.add_argument("--weights", type=Path, default=Paths().weights)
    parser.add_argument("--expected", type=Path, default=None,
                        help="Part 1 forecast file; defaults to the regression-tree forecast")
    parser.add_argument("--actual", type=Path, default=Paths().actual_returns)
    parser.add_argument("--risk-free", type=Path, default=root / "data" / "risk_free.csv")
    parser.add_argument("--tradability-data", type=Path,
                        help="directory for vendor flags; defaults to data/ for the main forecast")
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--tag", type=str, default="tree-local")
    parser.add_argument("--cost-bps", type=float, default=None)
    parser.add_argument("--cost-sweep", type=str, default="0,10,30,50",
                        help="comma separated one-way cost levels in bp for the sensitivity table; empty disables it")
    execution = parser.add_mutually_exclusive_group()
    execution.add_argument("--freeze-suspensions", action="store_true")
    execution.add_argument("--next-month-close", action="store_true",
                           help="rebalance at the next month's first trading close using daily quotes")
    execution.add_argument("--per-side-cost", action="store_true",
                           help="fund per-side buy and sell costs with immediate target execution")
    parser.add_argument("--no-figures", action="store_true")
    return parser


def main(argv: list[str] | None = None, *, close_execution: CloseExecution | None = None) -> int:
    arguments = build_parser().parse_args(argv)
    out_dir = arguments.out or (Paths().root / "part4_evaluation" / "reports" / arguments.tag)
    levels = [float(item) for item in arguments.cost_sweep.split(",") if item.strip()]
    expected_path = contracts.resolve_expected_returns(arguments.expected)
    tradability_data = arguments.tradability_data
    tree_input = expected_path.resolve() == Paths().expected_returns
    if tree_input:
        tradability_data = tradability_data or Paths().root / "data"
        if not (arguments.freeze_suspensions or arguments.per_side_cost):
            arguments.next_month_close = True
    if arguments.cost_bps is None:
        arguments.cost_bps = 10.0 if tree_input else 0.0
    written = evaluate(arguments.weights, expected_path, arguments.actual, out_dir,
                       risk_free_path=arguments.risk_free, cost_bps=arguments.cost_bps,
                       make_figures=not arguments.no_figures, cost_levels=levels or None,
                       tradability_data=tradability_data, freeze_suspensions=arguments.freeze_suspensions,
                       per_side_cost=arguments.per_side_cost, next_month_close=arguments.next_month_close,
                       close_execution=close_execution)
    for label, path in written.items():
        print(f"{label}: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
