"""Run and audit the STA4020 final experiment from the canonical local inputs."""

from __future__ import annotations

import argparse
from contextlib import contextmanager
import hashlib
import importlib.metadata
import json
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

from ..part1 import forecasts as return_forecasts
from ..part2 import risk
from ..part4 import cli, report as evaluation_report
from ..part4.backtest import ranked_equal_weight, run_close_backtest
from ..part4.metrics import sharpe_ratio
from ..part4.diagnostics import (
    MVO, final_attribution, forecast_promotion, high_coverage_portfolios, prediction_comparison,
    risk_comparison, table,
)
from ..shared.config import FinalExperimentConfig
from ..shared.contracts import (
    Paths, read_covariance_panel, read_weights, read_wide, target_dates, weights_to_wide,
)
from ..shared.execution_calendar import load_close_execution
from ..shared.market_data import monthly_panel, monthly_risk_free
from ..shared.tradability import load_eligibility
from . import checks
from .sample import load_part3_module


@contextmanager
def descriptor_path(data: Path, supplied: Path | None):
    if supplied is not None:
        yield supplied
        return
    with TemporaryDirectory(prefix="sta4020-descriptors-") as directory:
        subprocess.run(
            ["unzip", "-q", str(data / "addition" / "descriptors.zip"), "descriptors.pkl", "-d", directory],
            check=True,
        )
        yield Path(directory) / "descriptors.pkl"


def fingerprint(path: Path) -> dict:
    with path.open("rb") as handle:
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
    return {"bytes": path.stat().st_size, "sha256": digest}


def _validate_calendar(expected: pd.DataFrame, actual: pd.DataFrame) -> pd.Series:
    targets = target_dates(expected.index, actual.index)
    if len(expected.columns) != 50 or len(targets) < 60:
        raise ValueError("the final study requires the fixed 50-stock pool and at least 60 months")
    origins = expected.index.to_period("M")
    if (not origins.equals(pd.period_range(origins[0], origins[-1], freq="M"))
            or not pd.DatetimeIndex(targets).to_period("M").equals(origins + 1)):
        raise ValueError("the final study requires consecutive origins and exact next-month outcomes")
    return targets


def _audit_final_gates(
    chosen: Path,
    broad: Path,
    weights: Path,
    output: Path,
    targets: pd.Series,
    max_weight: float,
    commands: list[list[str]],
) -> pd.DataFrame:
    args = ["--expected", str(chosen), "--covariance", str(broad), "--weights", str(weights)]
    commands.append(["sta4020-check-artifacts", *args])
    if checks.check_artifacts(args):
        raise ValueError("final artifact contract failed")
    allocations = read_weights(weights)
    if allocations["Model"].nunique() != 5 or allocations["Weight"].max() > max_weight + 1e-9:
        raise ValueError("final target weights fail the five-strategy or weight cap check")
    coverage = pd.read_csv(broad.with_suffix(".coverage.csv"), parse_dates=["Formation", "Realization"])
    realized = coverage["Realization"].dropna()
    if not ((coverage.loc[realized.index, "Formation"] + pd.offsets.MonthEnd()) == realized).all():
        raise ValueError("factor realization dates are misaligned")
    diagnostics = pd.read_csv(output / "covariance_diagnostics.csv", index_col="method")
    if diagnostics.loc["B", "months_positive_definite"] != len(targets):
        raise ValueError("B must be positive definite at every origin")
    if diagnostics.loc["B", "max_top5_trace_share"] >= 0.95:
        raise ValueError("B covariance exceeds the top-five eigenvalue concentration gate")
    style_correlations = pd.read_csv(output / "style_correlations.csv", index_col=0).to_numpy()
    off_diagonal = ~np.eye(len(style_correlations), dtype=bool)
    style_vif = pd.read_csv(output / "style_vif.csv", index_col=0).to_numpy()
    if style_correlations[off_diagonal].max() >= 0.7 or style_vif.max() >= 5:
        raise ValueError("B style exposures exceed the correlation or VIF gate")
    return allocations


def run_final(
    root: Path,
    paths: Paths,
    tag: str,
    descriptors_path: Path | None,
    *,
    config: FinalExperimentConfig | None = None,
    mvo_turnover_penalty: float | None = None,
) -> None:
    if mvo_turnover_penalty is not None and (
        not np.isfinite(mvo_turnover_penalty) or mvo_turnover_penalty < 0
    ):
        raise ValueError("MVO turnover penalty must be finite and nonnegative")
    cfg = config or FinalExperimentConfig()
    data = root / "data"
    forecast_dir = root / "artifacts/part1" / tag
    risk_dir = root / "artifacts/part2" / tag
    allocation_dir = root / "artifacts/part3" / tag
    report = root / "part4_evaluation/reports" / tag
    experiments = report / "experiments"
    output = report / "tables"

    for directory in (forecast_dir, risk_dir, allocation_dir, report):
        if directory.exists():
            raise FileExistsError(f"tag {tag} is already in use at {directory}; choose a fresh --tag")
    output.mkdir(parents=True)

    expected, actual = read_wide(paths.expected_returns), read_wide(paths.actual_returns)
    targets = _validate_calendar(expected, actual)
    assets = sorted(set(expected.columns) & set(actual.columns))
    close_execution = load_close_execution(data, expected.index, assets)

    # Preload shared read-only frames once across all Part 3 allocations.
    part3 = load_part3_module(root)
    shared_eligibility = load_eligibility(data, expected.index, assets)
    shared_mcap = monthly_panel(pd.read_pickle(data / "mcap.pkl"), expected.index, assets)
    shared_rf = monthly_risk_free(data / "risk_free.csv", expected.index)
    covariance_cache: dict[Path, dict[pd.Timestamp, np.ndarray]] = {}
    commands: list[list[str]] = []

    def recorded_descriptor_args(descriptors: Path) -> list[str]:
        return ["--descriptors", str(descriptors)] if descriptors_path is not None else []

    def build_risk(method: str, destination: Path, descriptors: Path) -> Path:
        args = ["--method", method, "--output", str(destination)]
        if method == "broad-factor":
            args.append("--include-next-realization")
        commands.append(["sta4020-build-risk", *args, *recorded_descriptor_args(descriptors)])
        risk.main([*args, "--descriptors", str(descriptors)])
        return destination

    def allocate(
        name: str,
        forecast: Path,
        covariance: Path,
        *,
        aversion: float = cfg.part3.risk_aversion,
        cap_prior: bool = False,
        final: bool = False,
        reuse_weights: Path | None = None,
        copy_to_final_dir: bool = False,
    ) -> tuple[Path, Path]:
        print(f"Running {name}", flush=True)
        weights_dir = allocation_dir if final else allocation_dir / "experiments" / name
        weights = weights_dir / "Portfolio_Weights.csv"
        target = report if final else experiments / name
        if reuse_weights is not None:
            if copy_to_final_dir:
                weights_dir.mkdir(parents=True, exist_ok=True)
                for fname in (
                    "Portfolio_Weights.csv",
                    "Forecast_Portfolio_Metrics.csv",
                    "Tradability_Diagnostics.csv",
                ):
                    src = reuse_weights.parent / fname
                    if src.is_file():
                        shutil.copy2(src, weights_dir / fname)
            else:
                weights = reuse_weights
        else:
            cli_record = [
                "python", "part3_portfolio/Part3.py", "--expected", str(forecast),
                "--covariance", str(covariance), "--tradability-data", str(data),
                "--max-weight", str(cfg.part3.max_weight), "--risk-aversion", str(aversion),
                "--risk-free-data", str(data / "risk_free.csv"), "--output-dir", str(weights_dir),
                "--weights-only",
            ]
            if cap_prior:
                cli_record.extend(["--market-caps", str(data / "mcap.pkl")])
            commands.append(cli_record)
            if covariance not in covariance_cache:
                covariance_cache[covariance] = read_covariance_panel(covariance, assets=assets)
            part3.run_part3(
                forecast,
                covariance,
                paths.actual_returns,
                weights_dir,
                risk_aversion=aversion,
                max_weight=cfg.part3.max_weight,
                covariance_panel=covariance_cache[covariance],
                eligibility=shared_eligibility,
                market_caps=shared_mcap if cap_prior else None,
                origin_risk_free=shared_rf,
                weights_only=True,
            )

        eval_args = [
            "--expected", str(forecast), "--weights", str(weights), "--out", str(target),
            "--tradability-data", str(data), "--cost-bps", str(cfg.part4.cost_bps),
            "--next-month-close",
        ]
        if not final:
            eval_args.extend(["--cost-sweep", "", "--no-figures"])
        commands.append(["sta4020-evaluate", *eval_args])
        if cli.main(eval_args, close_execution=close_execution):
            raise ValueError(f"evaluation failed for {name}")
        return weights, target

    with descriptor_path(data, descriptors_path) as descriptors:
        broad = build_risk("broad-factor", risk_dir / "P2_Covariance.csv", descriptors)
        b_fm_weights, b_fm = allocate("risk-b", paths.expected_returns, broad)
        args = ["--output-dir", str(forecast_dir)]
        commands.append(["sta4020-build-returns", *args, *recorded_descriptor_args(descriptors)])
        return_forecasts.main([*args, "--descriptors", str(descriptors)])
        risk_runs = {"B": (broad, b_fm)}
        for label, method in (("A", "factor"), ("Sample", "sample"), ("Ledoit–Wolf", "ledoit-wolf")):
            cov = build_risk(method, risk_dir / f"{method}.csv", descriptors)
            _, evaluation = allocate(f"risk-{method}", paths.expected_returns, cov)
            risk_runs[label] = cov, evaluation

    forecast_reports = {"fm": b_fm}
    forecast_weights = {"fm": b_fm_weights}
    for name in ("extended", "historical"):
        w_path, evaluation = allocate(f"forecast-{name}", forecast_dir / f"{name}.csv", broad)
        forecast_reports[name] = evaluation
        forecast_weights[name] = w_path

    selection = prediction_comparison(forecast_dir, actual, data, expected.index, output)
    selection["high_coverage_years"] = high_coverage_portfolios(forecast_reports, data, output)
    portfolio_tables = [
        table(evaluation, "performance_summary").assign(forecast=name)
        for name, evaluation in forecast_reports.items()
    ]
    pd.concat(portfolio_tables).rename_axis("model").to_csv(output / "forecast_portfolios.csv")

    # Use the original FM for the full-window allocator comparison.
    chosen = forecast_dir / "fm.csv"
    weights, _ = allocate(
        "final", chosen, broad, final=True,
        reuse_weights=b_fm_weights, copy_to_final_dir=True,
    )
    portfolio_targets = weights_to_wide(read_weights(weights))
    reference_targets = portfolio_targets[MVO].reindex(columns=assets)
    final_returns = table(report, "oos_returns", parse_dates=True)
    rf = monthly_risk_free(data / "risk_free.csv", targets.values)
    extended_returns = table(forecast_reports["extended"], "oos_returns", parse_dates=True)[MVO]
    selection.update(
        fm_mvo_sharpe=sharpe_ratio(final_returns[MVO], rf),
        extended_mvo_sharpe=sharpe_ratio(extended_returns, rf),
    )
    development_months = max(24, len(targets) - 60)
    evaluation_months = pd.DatetimeIndex(targets.iloc[development_months:])
    development = forecast_promotion(
        read_wide(output / "monthly_ic.csv"), development_months,
        final_returns[MVO], extended_returns, rf,
    )
    selected = development["selected"]
    # Before the decision, the policy holds FM. A promotion applies prospectively.
    policy = reference_targets.copy()
    if selected == "extended":
        extended_targets = weights_to_wide(read_weights(forecast_weights["extended"]))[MVO]
        later_origins = expected.index[development_months:]
        policy.loc[later_origins, assets] = extended_targets.loc[later_origins, assets]
    policy_result = run_close_backtest(policy, close_execution, cost_bps=cfg.part4.cost_bps)
    benchmark = final_returns[cli.BENCHMARK]
    holdout = pd.DataFrame({
        "selected_policy": policy_result.returns,
        "fm": final_returns[MVO],
        cli.BENCHMARK: benchmark,
    }).loc[evaluation_months]
    holdout.to_csv(output / "forecast_holdout_returns.csv", index_label="Date")
    pd.DataFrame([
        {"Model": name, "Months": len(holdout), "Sharpe": sharpe_ratio(series, rf),
         **evaluation_report.sharpe_comparison(series, holdout[cli.BENCHMARK], rf)}
        for name, series in holdout.items() if name != cli.BENCHMARK
    ]).to_csv(output / "forecast_holdout.csv", index=False)
    selection.update(
        selected=selected, main_forecast="fm", development=development,
        evaluation_months=len(evaluation_months),
        evaluation_start=str(evaluation_months[0].date()),
        evaluation_end=str(evaluation_months[-1].date()),
    )
    (report / "model_selection.json").write_text(json.dumps(selection, indent=2) + "\n")

    forecast = read_wide(chosen)
    rank_metrics, rank_comparisons = [], []
    rank_returns = {}
    for count in (25, 20):
        label = f"FM Top {count} Equal Weight"
        rank_targets = ranked_equal_weight(forecast, shared_eligibility, count)
        result = run_close_backtest(rank_targets, close_execution, name=label, cost_bps=cfg.part4.cost_bps)
        rank_metrics.append({"Model": label, **result.metrics(risk_free=rf)})
        rank_returns[label] = result.returns
        for comparator in (cli.BENCHMARK, MVO):
            rank_comparisons.append(
                {"Model": label, "Benchmark": comparator,
                 **evaluation_report.sharpe_comparison(result.returns, final_returns[comparator], rf)}
            )
    pd.DataFrame(rank_metrics).to_csv(output / "rank_baselines.csv", index=False)
    pd.DataFrame(rank_comparisons).to_csv(output / "rank_baseline_comparisons.csv", index=False)
    pd.DataFrame(rank_returns).to_csv(output / "rank_baseline_returns.csv", index_label="Date")

    turnover_experiment = None
    if mvo_turnover_penalty is not None:
        coefficients = list(dict.fromkeys((0.0, mvo_turnover_penalty)))
        summaries, ledgers, targets_by_model, net_returns = [], [], [], {}
        for coefficient in coefficients:
            model = MVO if coefficient == 0 else f"MVO with turnover penalty ({coefficient:.16g})"
            stock_records, decision_records = [], []

            def choose(origin, stock, cash):
                eligible = shared_eligibility.loc[origin, assets]
                active = eligible.index[eligible].tolist()
                sigma = part3.covariance_at(
                    covariance_cache[broad], origin, active, panel_assets=assets,
                )
                target = part3.optimize_portfolio(
                    forecast.loc[origin, active], sigma, "Mean-Variance",
                    risk_aversion=cfg.part3.risk_aversion, max_weight=cfg.part3.max_weight,
                    turnover_penalty=coefficient, previous_weights=stock.loc[active].to_numpy(),
                )
                target = pd.Series(target, index=active).reindex(assets, fill_value=0.0)
                if coefficient == 0 and not np.allclose(
                    target, reference_targets.loc[origin], rtol=0, atol=1e-12,
                ):
                    raise ValueError(f"{origin.date()}: zero-penalty targets differ from the baseline MVO")
                if target.max() > cfg.part3.max_weight + 1e-9:
                    raise ValueError(f"{origin.date()}: target exceeds the MVO weight cap")
                stock_records.append(pd.DataFrame({
                    "Date": origin, "Asset": assets, "Weight": target.to_numpy(),
                    "Reference_Weight": stock.to_numpy(),
                }))
                decision_records.append({
                    "reference_cash_weight": cash,
                    "planned_turnover": float((target - stock).abs().sum()),
                })
                return target

            result = run_close_backtest(choose, close_execution, name=model, cost_bps=cfg.part4.cost_bps)
            net_returns[model] = result.returns
            decisions = pd.DataFrame(decision_records, index=close_execution.dates.index)
            fields = {"Model": model, "turnover_penalty": coefficient}
            summaries.append({**fields, **result.metrics(risk_free=rf),
                              "average_planned_turnover": decisions["planned_turnover"].mean()})
            ledgers.append(result.execution.join(decisions).assign(**fields))
            filled = result.weights.rename_axis(index="Date", columns="Asset").stack().rename("Executed_Weight")
            targets_by_model.append(pd.concat(stock_records).join(filled, on=["Date", "Asset"]).assign(**fields))

        turnover_dir = experiments / "mvo-turnover"
        turnover_dir.mkdir()
        pd.DataFrame(summaries).to_csv(turnover_dir / "performance_summary.csv", index=False)
        pd.concat(ledgers).to_csv(turnover_dir / "execution.csv", index_label="Date")
        pd.concat(targets_by_model).to_csv(turnover_dir / "portfolio_weights.csv", index=False)
        comparisons = [
            {"Model": model, "Benchmark": cli.BENCHMARK,
             **evaluation_report.sharpe_comparison(returns, benchmark, risk_free=rf)}
            for model, returns in net_returns.items()
        ]
        comparisons.extend(
            {"Model": model, "Benchmark": MVO,
             **evaluation_report.sharpe_comparison(returns, net_returns[MVO], risk_free=rf)}
            for model, returns in net_returns.items() if model != MVO
        )
        pd.DataFrame(comparisons).to_csv(turnover_dir / "sharpe_comparison.csv", index=False)
        turnover_experiment = {
            "coefficients": coefficients,
            "reference": "Stock weights after the prior actual fills, marked to the current decision month's final close, including cash in NAV; cash at inception.",
            "penalty": "Coefficient times the sum of absolute stock weight changes, including purchases from cash. Ineligible holdings are fixed at zero in the target and contribute a constant to the objective.",
            "cost_bps_per_side": cfg.part4.cost_bps,
            "output": "experiments/mvo-turnover",
        }
    variants = []
    for aversion in cfg.part3.sensitivity_aversions:
        for prior in cfg.part3.sensitivity_priors:
            evaluation = report
            if (aversion, prior) != (cfg.part3.risk_aversion, "Uniform"):
                _, evaluation = allocate(
                    f"allocation-{aversion}-{prior.split()[0].lower()}",
                    chosen, broad, aversion=aversion, cap_prior=prior == "Market cap",
                )
            variants.append(table(evaluation, "performance_summary").assign(aversion=aversion, prior=prior))
    pd.concat(variants).rename_axis("model").to_csv(output / "portfolio_sensitivity.csv")
    pd.concat({name: table(result, "performance_summary") for name, (_, result) in risk_runs.items()},
              names=["method", "model"]).to_csv(output / "risk_portfolios.csv")

    risk_comparison({method: path for method, (path, _) in risk_runs.items()},
                    portfolio_targets, forecast, actual, data, output)
    final_attribution(broad, report, forecast, actual, output)
    allocations = _audit_final_gates(chosen, broad, weights, output, targets, cfg.part3.max_weight, commands)

    archive = data / "addition/descriptors.zip"
    inputs = [paths.expected_returns, paths.actual_returns, paths.universe]
    inputs.extend(path for path in (archive, descriptors_path) if path is not None and path.is_file())
    inputs.extend(data / name for name in (
        "monthly_returns.pkl", "mcap.pkl", "BLACKLIST.pkl",
        "UNTRADABLE.pkl", "risk_free.csv", "price.h5", "daily_amount.pkl",
    ))

    def relative(path) -> str:
        target_path = Path(path).resolve()
        return str(target_path.relative_to(root)) if target_path.is_relative_to(root) else str(target_path)

    manifest = {
        "tag": tag,
        "python": sys.version.split()[0],
        "packages": {name: importlib.metadata.version(name)
                     for name in ("numpy", "pandas", "scipy", "h5py", "scikit-learn", "matplotlib")},
        "config": cfg.to_dict(),
        "inputs": {relative(path): fingerprint(path) for path in inputs},
        "origins": [str(expected.index[0].date()), str(expected.index[-1].date())],
        "realization": [str(targets.iloc[0].date()), str(targets.iloc[-1].date())],
        "months": len(targets),
        "assets": len(expected.columns),
        "strategies": allocations["Model"].nunique(),
        "cost_bps_per_side": cfg.part4.cost_bps,
        "execution": {
            "mode": "next_month_close",
            "calendar": relative(output / "execution_calendar.csv"),
            "prices": relative(data / "price.h5"),
            "decision": "after the decision month's final trading close",
            "fill": "next month's first trading close, subject to valid quote and trading flags",
            "returns": "calendar-month mark-to-market with old holdings until execution",
            "budget": "Keep frozen shares; scale allowed targets only when their total exceeds available funds.",
            "availability": "Vendor release times are unavailable; inputs dated through month-end are assumed available before execution.",
        },
        "target_cap": cfg.part3.max_weight,
        "main_forecast": "fm",
        "selected_forecast": selected,
        "reproduce": shlex.join([
            "uv", "run", "--locked", "--extra", "risk", "--extra", "final", "sta4020-run-final",
            "--tag", tag + "-replay", *recorded_descriptor_args(descriptors_path),
            *([] if mvo_turnover_penalty is None else ["--mvo-turnover-penalty", str(mvo_turnover_penalty)]),
        ]),
        "command_note": "Run subcommands in the locked risk and final uv environment from the repository root.",
        "commands": [shlex.join(relative(arg) if arg.startswith(str(root) + "/") else arg
                                for arg in command) for command in commands],
    }
    if turnover_experiment is not None:
        manifest["mvo_turnover_experiment"] = turnover_experiment
    (report / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Final evaluation and diagnostics: {report}", flush=True)


def main(argv=None) -> int:
    paths = Paths()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", default="final", help="new output directory name, separate from interim runs")
    parser.add_argument("--descriptors", type=Path, help="optional extracted descriptor pickle")
    parser.add_argument("--mvo-turnover-penalty", type=float,
                        help="compare a nonnegative MVO stock turnover coefficient with zero")
    args = parser.parse_args(argv)
    if not args.tag.startswith("final") or not args.tag.replace("-", "").isalnum():
        parser.error("tag must start with 'final' and contain only letters, digits and hyphens")
    if args.descriptors is not None:
        args.descriptors = args.descriptors.resolve()
    if args.mvo_turnover_penalty is not None and (
        not np.isfinite(args.mvo_turnover_penalty) or args.mvo_turnover_penalty < 0
    ):
        parser.error("--mvo-turnover-penalty must be finite and nonnegative")
    run_final(paths.root, paths, args.tag, args.descriptors, mvo_turnover_penalty=args.mvo_turnover_penalty)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
