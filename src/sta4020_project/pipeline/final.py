"""Replay the 50-stock regression-tree experiment in fresh, isolated directories."""
import argparse
import re
from pathlib import Path
import json
from contextlib import contextmanager
import hashlib
import subprocess
from tempfile import TemporaryDirectory
from dataclasses import replace

import h5py
import numpy as np
import pandas as pd

from .sample import load_part3_module
from ..shared.config import FinalExperimentConfig
from ..shared.contracts import (
    read_covariance_panel,
    read_weights,
    read_wide,
    weights_to_wide,
    Paths, target_dates,
)
from ..shared.execution_calendar import load_close_execution
from ..shared.market_data import monthly_panel, monthly_risk_free
from ..shared.tradability import load_eligibility
from ..part4 import cli, report as evaluation_report
from ..part4.backtest import ranked_equal_weight, run_close_backtest
from ..part4.diagnostics import MVO, table, risk_comparison, final_attribution
from ..shared import tradability
from ..part2 import risk, styles, broad_risk
from risk_model.stable_risk import (
    shrink_covariance,
    estimate_factor_covariance,
    estimate_specific_variance,
)
from risk_model.integration import compute_asset_covariance
from risk_model.factor_model import fit_factor_model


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


def run_final(root: Path, paths: Paths, tag: str, descriptors_path: Path | None = None, *,
              config: FinalExperimentConfig | None = None, mvo_turnover_penalty: float = 0.001) -> None:
    if not re.fullmatch(r"tree(?:-[a-zA-Z0-9_-]+)?", tag):
        raise ValueError("Use a tree- prefixed output tag.")
    if not np.isfinite(mvo_turnover_penalty) or mvo_turnover_penalty <= 0:
        raise ValueError("The comparison requires a positive turnover penalty.")
    data = root / "data"
    risk_dir = root / "artifacts/part2" / tag
    allocation_dir = root / "artifacts/part3" / tag
    report = root / "part4_evaluation/reports" / tag
    experiments = report / "experiments"
    output = report / "tables"
    for directory in (risk_dir, allocation_dir, report):
        if directory.exists():
            raise FileExistsError(f"{directory} exists. Choose a fresh --tag tree-...")
    broad = risk_dir / "P2_Covariance.csv"
    cfg = config or FinalExperimentConfig()
    chosen = paths.expected_returns
    expected = read_wide(chosen)
    actual = read_wide(paths.actual_returns)
    origins = expected.index
    pool = pd.Index(pd.read_csv(paths.universe).Asset)
    if len(pool) != 50 or set(pool) != set(expected) or set(pool) != set(actual):
        raise ValueError("Universe and both monthly panels must agree on 50 stocks")
    _validate_calendar(expected, actual)
    for directory in (risk_dir, allocation_dir, report, experiments, output):
        directory.mkdir(parents=True, exist_ok=False)
    if not (
        np.allclose(expected.loc[origins[0], pool], pd.read_csv(paths.universe).Initial_Expected_Return)
    ):
        raise ValueError("First forecast disagrees with the locked tree universe")
    # Match the original single-exit proxy for all terminal quote series in this pool.
    # No external listing dates. The final observed close's month is the exit month.
    # Exclude at that month's end, carry last specific variance outside the active block.
    with h5py.File(data / "price.h5") as f:
        p = f["price"]
        days = pd.DatetimeIndex(p["axis1"][:])
        cols = pd.Index(p["axis0"].asstr()[:])
        last = {
            a: pd.Series(p["block0_values"][:, cols.get_loc(a)], index=days).last_valid_index()
            for a in pool
        }
    exits = {
        a: dt + pd.offsets.MonthEnd(0)
        for a, dt in last.items()
        if dt + pd.offsets.MonthEnd(0) <= origins[-1]
        and dt.day < days[days.to_period("M") == dt.to_period("M")][-1].day
    }

    print("Terminal quote proxy", exits, flush=True)
    pd.DataFrame([dict(Asset=a, LastQuoted=last[a], ExcludeFrom=dt) for a, dt in exits.items()]).to_csv(
        output / "terminal_quote_proxy.csv", index=False
    )

    def build_risk():
        dates = pd.date_range(cfg.part2.history_start, origins[-1], freq=pd.offsets.MonthEnd())
        returns = monthly_panel(pd.read_pickle(data / "monthly_returns.pkl"), dates, pool)
        history = broad_risk.load_history(data, descriptors_path, origins, pool, dates[0], cfg.part2.broad_start)
        broad_risk.write_broad_risk(broad, history, origins, pool)
        panel, impute = styles.load_risk_panel(data, returns, descriptors_path)
        impute.to_csv(risk_dir / "factor.imputation.csv")
        active = tradability.active_mask(dates, pool)

        # Model A. Each realized month uses the previous exposures for surviving stocks.
        # Estimate the common-factor covariance from the full history and freeze departed stocks.
        def narrow():
            ret = []
            residuals = np.full((len(dates) - 1, len(pool)), np.nan)
            for i, date in enumerate(dates[1:], 1):
                live = active.loc[date].to_numpy()
                sub = slice(i - 1, i + 1)
                r = fit_factor_model(
                    replace(
                        panel,
                        dates=panel.dates[sub],
                        asset_ids=panel.asset_ids[live],
                        returns=panel.returns[sub, live],
                        style_values=panel.style_values[sub, live],
                        market_caps=panel.market_caps[sub, live],
                        industry_membership=panel.industry_membership[sub, live],
                    )
                )
                ret.append(r.factor_returns[0])
                residuals[i - 1, live] = r.residuals[0]
                if date not in origins:
                    continue
                fac = estimate_factor_covariance(np.asarray(ret), eigenfactor_adjustment=False)
                specific = estimate_specific_variance(residuals[:i, live])
                cov = np.diag(np.nanvar(residuals[:i], axis=0, ddof=1))
                cov[np.ix_(live, live)] = compute_asset_covariance(r.exposures[1], fac, specific)
                yield cov

        risk.write_covariances(risk_dir / "factor.csv", origins, pool, narrow())

        def sample(shrink):
            for date in origins:
                live = active.loc[date].to_numpy()
                raw = returns.loc[:date, live]
                est = raw.cov().to_numpy()
                if shrink:
                    est = shrink_covariance(est, method="ledoit_wolf", returns=raw.to_numpy())
                cov = np.diag(returns.where(active).loc[:date].var().to_numpy())
                cov[np.ix_(live, live)] = est
                yield cov

        for filename, shrink in [("sample", False), ("ledoit-wolf", True)]:
            risk.write_covariances(risk_dir / (filename + ".csv"), origins, pool, sample(shrink))
        print("Computed all four risk estimates.", flush=True)

    def evaluate_tree():
        targets = _validate_calendar(expected, actual)
        assets = sorted(set(expected.columns) & set(actual.columns))
        close_execution = load_close_execution(data, expected.index, assets)

        # Preload shared read-only frames once across all Part 3 allocations.
        part3 = load_part3_module(root)
        shared_eligibility = load_eligibility(data, expected.index, assets)
        shared_mcap = monthly_panel(pd.read_pickle(data / "mcap.pkl"), expected.index, assets)
        shared_rf = monthly_risk_free(data / "risk_free.csv", expected.index)
        covariance_cache: dict[Path, dict[pd.Timestamp, np.ndarray]] = {}

        def allocate(
            name: str,
            forecast: Path,
            covariance: Path,
            *,
            aversion: float = cfg.part3.risk_aversion,
            cap_prior: bool = False,
            final: bool = False,
        ) -> tuple[Path, Path]:
            print(f"Running {name}", flush=True)
            weights_dir = allocation_dir if final else allocation_dir / "experiments" / name
            weights = weights_dir / "Portfolio_Weights.csv"
            target = report if final else experiments / name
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
                "--expected",
                str(forecast),
                "--weights",
                str(weights),
                "--out",
                str(target),
                "--tradability-data",
                str(data),
                "--cost-bps",
                str(cfg.part4.cost_bps),
                "--next-month-close",
                "--actual",
                str(paths.actual_returns),
            ]
            if not final:
                eval_args.extend(["--cost-sweep", "", "--no-figures"])

            if cli.main(eval_args, close_execution=close_execution):
                raise ValueError(f"evaluation failed for {name}")
            return weights, target

        weights, _ = allocate("tree", chosen, broad, final=True)
        portfolio_targets = weights_to_wide(read_weights(weights))
        reference_targets = portfolio_targets[MVO].reindex(columns=assets)
        final_returns = table(report, "oos_returns", parse_dates=True)
        rf = monthly_risk_free(data / "risk_free.csv", targets.values)
        benchmark = final_returns[cli.BENCHMARK]
        forecast = expected
        rank_metrics, rank_comparisons = [], []
        rank_returns = {}
        for count in (25, 20):
            label = f"Tree Top {count} Equal Weight"
            rank_targets = ranked_equal_weight(forecast, shared_eligibility, count)
            result = run_close_backtest(
                rank_targets, close_execution, name=label, cost_bps=cfg.part4.cost_bps
            )
            rank_metrics.append({"Model": label, **result.metrics(risk_free=rf)})
            rank_returns[label] = result.returns
            for comparator in (cli.BENCHMARK, MVO):
                rank_comparisons.append(
                    {
                        "Model": label,
                        "Benchmark": comparator,
                        **evaluation_report.sharpe_comparison(
                            result.returns, final_returns[comparator], rf
                        ),
                    }
                )
        pd.DataFrame(rank_metrics).to_csv(output / "rank_baselines.csv", index=False)
        pd.DataFrame(rank_comparisons).to_csv(output / "rank_baseline_comparisons.csv", index=False)
        pd.DataFrame(rank_returns).to_csv(output / "rank_baseline_returns.csv", index_label="Date")

        coefficients = list(dict.fromkeys((0.0, mvo_turnover_penalty)))
        summaries, ledgers, targets_by_model, net_returns = [], [], [], {}
        for coefficient in coefficients:
            model = MVO if coefficient == 0 else f"MVO with turnover penalty ({coefficient:.16g})"
            stock_records, decision_records = [], []

            def choose(origin, stock, cash):
                eligible = shared_eligibility.loc[origin, assets]
                active = eligible.index[eligible].tolist()
                sigma = part3.covariance_at(
                    covariance_cache[broad],
                    origin,
                    active,
                    panel_assets=assets,
                )
                target = part3.optimize_portfolio(
                    forecast.loc[origin, active],
                    sigma,
                    "Mean-Variance",
                    risk_aversion=cfg.part3.risk_aversion,
                    max_weight=cfg.part3.max_weight,
                    turnover_penalty=coefficient,
                    previous_weights=stock.loc[active].to_numpy(),
                )
                target = pd.Series(target, index=active).reindex(assets, fill_value=0.0)
                if coefficient == 0 and not np.allclose(
                    target,
                    reference_targets.loc[origin],
                    rtol=0,
                    atol=1e-12,
                ):
                    raise ValueError(
                        f"{origin.date()}: zero-penalty targets differ from the baseline MVO"
                    )
                if target.max() > cfg.part3.max_weight + 1e-9:
                    raise ValueError(f"{origin.date()}: target exceeds the MVO weight cap")
                stock_records.append(
                    pd.DataFrame(
                        {
                            "Date": origin,
                            "Asset": assets,
                            "Weight": target.to_numpy(),
                            "Reference_Weight": stock.to_numpy(),
                        }
                    )
                )
                decision_records.append(
                    {
                        "reference_cash_weight": cash,
                        "planned_turnover": float((target - stock).abs().sum()),
                    }
                )
                return target

            result = run_close_backtest(
                choose, close_execution, name=model, cost_bps=cfg.part4.cost_bps
            )
            net_returns[model] = result.returns
            decisions = pd.DataFrame(decision_records, index=close_execution.dates.index)
            fields = {"Model": model, "turnover_penalty": coefficient}
            summaries.append(
                {
                    **fields,
                    **result.metrics(risk_free=rf),
                    "average_planned_turnover": decisions["planned_turnover"].mean(),
                }
            )
            ledgers.append(result.execution.join(decisions).assign(**fields))
            filled = (
                result.weights.rename_axis(index="Date", columns="Asset")
                .stack()
                .rename("Executed_Weight")
            )
            targets_by_model.append(
                pd.concat(stock_records).join(filled, on=["Date", "Asset"]).assign(**fields)
            )

        turnover_dir = experiments / "mvo-turnover"
        turnover_dir.mkdir(exist_ok=True)
        pd.DataFrame(summaries).to_csv(turnover_dir / "performance_summary.csv", index=False)
        pd.concat(ledgers).to_csv(turnover_dir / "execution.csv", index_label="Date")
        pd.concat(targets_by_model).to_csv(turnover_dir / "portfolio_weights.csv", index=False)
        comparisons = [
            {
                "Model": model,
                "Benchmark": cli.BENCHMARK,
                **evaluation_report.sharpe_comparison(returns, benchmark, risk_free=rf),
            }
            for model, returns in net_returns.items()
        ]
        comparisons.extend(
            {
                "Model": model,
                "Benchmark": MVO,
                **evaluation_report.sharpe_comparison(returns, net_returns[MVO], risk_free=rf),
            }
            for model, returns in net_returns.items()
            if model != MVO
        )
        pd.DataFrame(comparisons).to_csv(turnover_dir / "sharpe_comparison.csv", index=False)
        variants = []
        for aversion in cfg.part3.sensitivity_aversions:
            for prior in cfg.part3.sensitivity_priors:
                evaluation = report
                if (aversion, prior) != (cfg.part3.risk_aversion, "Uniform"):
                    _, evaluation = allocate(
                        f"allocation-{aversion}-{prior.split()[0].lower()}",
                        chosen,
                        broad,
                        aversion=aversion,
                        cap_prior=prior == "Market cap",
                    )
                variants.append(
                    table(evaluation, "performance_summary").assign(aversion=aversion, prior=prior)
                )
        pd.concat(variants).rename_axis("model").to_csv(output / "portfolio_sensitivity.csv")

        risk_comparison(
            {
                "B": broad,
                "A": risk_dir / "factor.csv",
                "Sample": risk_dir / "sample.csv",
                "Ledoit–Wolf": risk_dir / "ledoit-wolf.csv",
            },
            portfolio_targets,
            forecast,
            actual,
            data,
            output,
        )
        final_attribution(broad, report, forecast, actual, output)
        finish()

    def finish():
        weights = allocation_dir / "Portfolio_Weights.csv"
        portfolio_targets = weights_to_wide(read_weights(weights))
        final_returns = table(report, "oos_returns", parse_dates=True)
        shared_eligibility = load_eligibility(data, origins, pool)
        rf = monthly_risk_free(data / "risk_free.csv", actual.index)
        if not (final_returns.index.equals(actual.index)):
            raise ValueError("Realised dates do not match the backtest")
        if not ((origins + pd.offsets.MonthEnd()).equals(actual.index)):
            raise ValueError("Each forecast must map to the next calendar month")
        if not (
            len(final_returns) == 116
            and len(portfolio_targets) == 5
            and np.isfinite(final_returns.to_numpy()).all()
        ):
            raise ValueError("Expected five strategies and 116 finite monthly results")
        for panel in portfolio_targets.values():
            if not (
                panel.max().max() <= 0.1 + 1e-9
                and panel.min().min() >= -1e-10
                and np.allclose(panel.sum(axis=1), 1)
            ):
                raise ValueError("Weights must sum to one and lie between zero and 10%")
            if not (panel.where(~shared_eligibility).fillna(0).abs().max().max() < 1e-10):
                raise ValueError("Ineligible stocks have nonzero target weights")
        excess = final_returns.sub(rf, axis=0)
        (excess.rolling(24).mean() / excess.rolling(24).std(ddof=1) * np.sqrt(12)).dropna().to_csv(
            output / "rolling_sharpe_24m.csv"
        )
        inputs = [
            chosen,
            paths.actual_returns,
            paths.universe,
            descriptors_path or data / "addition/descriptors.zip",
            data / "price.h5",
            data / "monthly_returns.pkl",
            data / "risk_free.csv",
            data / "BLACKLIST.pkl",
            data / "UNTRADABLE.pkl",
            data / "mcap.pkl",
        ]
        # Style correlations are evaluated on active stocks only, excluding zero exposure rows.
        with np.load(broad.with_suffix(".components.npz")) as b:
            style = table(report, "style_vif").columns
            mats = [np.corrcoef(z[z[:, 0] != 0, 2:], rowvar=False) for z in b["exposures"]]
            vif = pd.DataFrame(
                [np.diag(np.linalg.inv(mat)) for mat in mats], index=origins, columns=style
            )
            vif.to_csv(output / "style_vif.csv")
            corrs = np.median(np.abs(mats), axis=0)
            pd.DataFrame(corrs, index=style, columns=style).to_csv(output / "style_correlations.csv")
            print(
                "Max VIF",
                vif.max().max(),
                "max off-diagonal correlation",
                np.max(corrs - np.eye(len(style))),
            )
            if not (vif.max().max() < 5 and np.max(corrs - np.eye(len(style))) < 0.7):
                raise ValueError("Tree style exposures fail the VIF or correlation check")
        if not (table(report, "covariance_diagnostics").loc["B", "months_positive_definite"] == 116):
            raise ValueError("Model B must be positive definite in every month")
        turnover_experiment = dict(
            penalty=mvo_turnover_penalty, baseline=0, folder="experiments/mvo-turnover"
        )
        info = {
            "forecast": "Regression Tree",
            "fixed_pool": "Regression Tree",
            "config": cfg.to_dict(),
            "dates": [str(final_returns.index[0]), str(final_returns.index[-1])],
            "exit_proxy": "Last observed trading month for each terminal quote series. Inactive at that month-end. Frozen specific risk, cash proxy at last mark. See terminal_quote_proxy.csv.",
            "turnover": turnover_experiment,
            "inputs": {(str(p.relative_to(root)) if p.is_relative_to(root) else p.name): fingerprint(p) for p in inputs},
        }
        (report / "tree_run.json").write_text(json.dumps(info, indent=2))
        print("COMPLETE")

    if exits != tradability.TREE_EXITS:
        raise ValueError("Quote history differs from the published tree exit assumptions.")
    build_risk()
    evaluate_tree()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", default="tree-replay", help="Fresh tag beginning with tree-")
    parser.add_argument("--descriptors", type=Path, help="Optional extracted descriptors.pkl")
    parser.add_argument("--mvo-turnover-penalty", type=float, default=0.001)
    args = parser.parse_args(argv)
    paths = Paths()
    run_final(paths.root, paths, args.tag, args.descriptors, mvo_turnover_penalty=args.mvo_turnover_penalty)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
