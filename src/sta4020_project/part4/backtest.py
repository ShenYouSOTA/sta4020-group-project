"""Out-of-sample backtest engine with explicit execution modes."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum

import numpy as np
import pandas as pd
from scipy.optimize import brentq

from ..shared.execution_calendar import CloseExecution
from . import metrics as metric


class ExecutionMode(StrEnum):
    """How monthly rebalances handle trading restrictions and transaction costs."""

    LEGACY_HALF_L1 = "legacy_half_l1"
    IMMEDIATE_PER_SIDE = "immediate_per_side"
    FROZEN_PER_SIDE = "frozen_per_side"
    NEXT_MONTH_CLOSE = "next_month_close"


@dataclass
class BacktestResult:
    """Realised performance of one weight path."""

    name: str
    returns: pd.Series
    gross_returns: pd.Series
    costs: pd.Series
    turnovers: pd.Series
    weights: pd.DataFrame
    execution: pd.DataFrame | None = None

    def metrics(self, risk_free=0.0, periods_per_year: int = 12) -> dict:
        values = metric.summary(self.returns, risk_free=risk_free, periods_per_year=periods_per_year)
        values["average_turnover"] = float(self.turnovers.mean()) if len(self.turnovers) else float("nan")
        values["annual_turnover"] = values["average_turnover"] * periods_per_year
        values["total_cost"] = float(self.costs.sum())
        return values


def equal_weight(origins: pd.Index, assets: list[str]) -> pd.DataFrame:
    """Constant equal-weight portfolio on the same origins and universe."""
    columns = list(assets)
    return pd.DataFrame(1.0 / len(columns), index=pd.DatetimeIndex(origins), columns=columns)


def benchmark_targets(origins, assets, eligibility=None) -> pd.DataFrame:
    if eligibility is None:
        return equal_weight(origins, assets)
    eligible = eligibility.loc[origins, assets]
    return eligible.div(eligible.sum(axis=1), axis=0)


def ranked_equal_weight(expected: pd.DataFrame, eligibility: pd.DataFrame, count: int) -> pd.DataFrame:
    """Give equal weight to the highest-scoring eligible names, breaking ties by ticker."""
    scores = expected.sort_index(axis=1).where(eligibility)
    if count < 1 or (scores.notna().sum(axis=1) < count).any():
        raise ValueError(f"ranking requires at least {count} eligible scores at every origin")
    return scores.rank(axis=1, ascending=False, method="first").le(count).astype(float) / count


def execute_rebalance(target, previous, suspended, cost_rate):
    """Solve the post-fee stock budget while keeping suspended shares fixed."""
    if not 0 <= cost_rate < 1:
        raise ValueError("per-side transaction cost must be in [0, 1)")
    if np.any(target[suspended] > 1e-10):
        raise ValueError("target requires purchases in a suspended name")
    frozen = np.where(suspended, previous, 0.0)
    budget = 1.0 - frozen.sum()

    def turnover(fee):
        holdings = frozen + target * (budget - fee)
        return np.abs(holdings - previous).sum()

    fee = (brentq(lambda value: value - cost_rate * turnover(value), 0.0, budget,
                  xtol=1e-14) if cost_rate and budget > 0 else 0.0)
    return (frozen + target * (budget - fee)) / (1.0 - fee), turnover(fee), fee


def _resolve_execution_mode(
    execution_mode: ExecutionMode | None,
    suspensions: pd.DataFrame | None,
) -> ExecutionMode:
    if execution_mode is not None:
        if execution_mode == ExecutionMode.FROZEN_PER_SIDE and suspensions is None:
            raise ValueError("FROZEN_PER_SIDE execution requires a suspensions mask")
        return execution_mode
    return ExecutionMode.FROZEN_PER_SIDE if suspensions is not None else ExecutionMode.LEGACY_HALF_L1


def _delayed_rebalance(target, previous, blocked, buy_blocked, cost_rate):
    """Reserve cash for unfilled targets and fund fees from available cash."""
    frozen = np.where(blocked, previous, 0.0)
    budget = max(0.0, 1.0 - frozen.sum())
    fill_target = np.where(blocked, 0.0, target)
    ceilings = np.where(buy_blocked & ~blocked, previous, np.inf)

    def holdings(fee):
        desired = np.minimum(fill_target * (1.0 - fee), ceilings)
        desired_total = desired.sum()
        available = max(0.0, budget - fee)
        if desired_total > available:
            desired *= available / desired_total
        return frozen + desired

    def turnover(fee):
        return np.abs(holdings(fee) - previous).sum()

    fee = brentq(lambda value: value - cost_rate * turnover(value), 0, budget, xtol=1e-14)
    return holdings(fee), turnover(fee), fee


def run_close_backtest(weights: pd.DataFrame | Callable[[pd.Timestamp, pd.Series, float], pd.Series],
                       execution: CloseExecution, *,
                       name: str = "", cost_bps: float = 0.0) -> BacktestResult:
    """Fill fixed targets or decide from the marked stock and cash weights at month-end."""
    if not 0 <= cost_bps < 10_000:
        raise ValueError("per-side transaction cost must be in [0, 10000) bp")
    assets = execution.before_growth.columns
    origins = execution.dates.index
    if callable(weights):
        choose_target = weights
    else:
        panel = weights.reindex(columns=assets)
        if not panel.index.equals(origins):
            raise ValueError("target weights must cover the execution calendar")

        def choose_target(origin, stock, cash):
            return panel.loc[origin]

    stock = np.zeros(len(assets))
    cash = 1.0
    rows, executed = [], []
    for origin in origins:
        reference = pd.Series(stock, index=assets, copy=True)
        target = choose_target(origin, reference, cash).reindex(assets).to_numpy(dtype=float)
        if not np.isfinite(target).all() or (target < 0).any() or abs(target.sum() - 1.0) > 1e-6:
            raise ValueError(f"{origin.date()}: invalid target weights")
        before = execution.before_growth.loc[origin].to_numpy()
        after = execution.after_growth.loc[origin].to_numpy()
        if (np.isnan(before) & (stock > 0)).any():
            raise ValueError(f"{origin.date()}: missing valuation for an existing position")
        marked = stock * np.where(np.isnan(before), 1.0, before)
        pre_nav = marked.sum() + cash

        # The documented delisting proxy is a cash settlement, outside market turnover.
        settlement = execution.settlement.loc[origin].to_numpy()
        settled = marked[settlement].sum()
        marked[settlement] = 0.0
        previous = marked / pre_nav
        blocked = execution.blocked.loc[origin].to_numpy()
        buy_blocked = execution.buy_blocked.loc[origin].to_numpy()
        holdings, traded, fee = _delayed_rebalance(
            target, previous, blocked, buy_blocked, cost_bps / 1e4)
        if (np.isnan(after) & (holdings > 0)).any():
            raise ValueError(f"{origin.date()}: missing valuation for an executed position")
        realised = np.where(np.isnan(after), 1.0, after)
        post_nav = 1.0 - fee
        cash_value = max(0.0, post_nav - holdings.sum())
        end_values = holdings * realised
        end_nav = end_values.sum() + cash_value
        if not end_nav > 0:
            raise ValueError(f"{origin.date()}: portfolio wealth exhausted")
        stock, cash = end_values / end_nav, cash_value / end_nav
        executed.append(holdings / post_nav)
        rows.append({
            "pre_trade_return": pre_nav - 1.0,
            "post_trade_return": end_nav / post_nav - 1.0,
            "gross": pre_nav * end_nav / post_nav - 1.0,
            "net": pre_nav * end_nav - 1.0,
            "cost": fee,
            "turnover": traded,
            "cash_weight": cash_value / post_nav,
            "settlement_weight": settled / pre_nav,
        })
    ledger = pd.DataFrame(rows, index=origins).join(execution.dates)
    monthly = ledger.set_index("RealisationMonth").rename_axis("realised_date")
    return BacktestResult(
        name or "portfolio", monthly["net"], monthly["gross"], monthly["cost"],
        ledger["turnover"], pd.DataFrame(executed, index=origins, columns=assets), ledger,
    )


def run_backtest(weights: pd.DataFrame, realised: pd.DataFrame, mapping: pd.Series,
                 *, name: str = "", cost_bps: float = 0.0,
                 suspensions: pd.DataFrame | None = None,
                 execution_mode: ExecutionMode | None = None,
                 close_execution: CloseExecution | None = None) -> BacktestResult:
    """Simulate one weight path."""
    mode = _resolve_execution_mode(execution_mode, suspensions)
    if mode == ExecutionMode.NEXT_MONTH_CLOSE:
        if close_execution is None:
            raise ValueError("next-month close execution requires daily close inputs")
        return run_close_backtest(weights, close_execution, name=name, cost_bps=cost_bps)
    assets = list(realised.columns)
    weights = weights.reindex(columns=assets).sort_index()
    no_blocks = np.zeros(len(assets), dtype=bool)

    rows, executed = [], []
    drifted_weights = None
    for origin, target in mapping.items():
        if origin not in weights.index:
            continue
        if target not in realised.index:
            raise ValueError(f"realised return for {target.date()} is missing")
        w = weights.loc[origin].to_numpy(dtype=float)
        if not np.isfinite(w).all():
            raise ValueError(f"{origin.date()}: weights contain NaN")
        if abs(w.sum() - 1.0) > 1e-6:
            raise ValueError(f"{origin.date()}: weights sum to {w.sum():.8f}, not one")
        if (w < -1e-10).any():
            raise ValueError(f"{origin.date()}: negative weights violate the long-only constraint")

        r = realised.loc[target].to_numpy(dtype=float)
        if not np.isfinite(r).all():
            raise ValueError(f"{target.date()}: realised returns contain NaN")

        if mode in (ExecutionMode.FROZEN_PER_SIDE, ExecutionMode.IMMEDIATE_PER_SIDE):
            previous = np.zeros_like(w) if drifted_weights is None else drifted_weights
            blocked = (
                suspensions.loc[origin, assets].to_numpy(dtype=bool)
                if mode == ExecutionMode.FROZEN_PER_SIDE
                else no_blocks
            )
            w, traded, cost = execute_rebalance(w, previous, blocked, cost_bps / 1e4)
            gross = float(w @ r)
            net = (1.0 - cost) * (1.0 + gross) - 1.0
        else:
            traded = (float(np.abs(w).sum()) if drifted_weights is None
                      else float(0.5 * np.abs(w - drifted_weights).sum()))
            gross = float(w @ r)
            cost = cost_bps / 1e4 * traded
            net = gross - cost
        executed.append(w)
        rows.append({
            "origin": origin,
            "realised_date": target,
            "gross": gross,
            "cost": cost,
            "net": net,
            "turnover": traded,
        })
        holdings = w * (1.0 + r)
        if holdings.sum() <= 0:
            raise ValueError(f"{target.date()}: portfolio wealth exhausted")
        drifted_weights = holdings / holdings.sum()

    if not rows:
        raise ValueError("no origin produced a realised return")

    table = pd.DataFrame(rows).set_index("realised_date")
    if table.index.has_duplicates:
        duplicates = table.index[table.index.duplicated()].unique()
        raise ValueError(f"duplicated realised dates: {list(duplicates[:3])}")

    return BacktestResult(
        name=name or "portfolio",
        returns=table["net"].sort_index(),
        gross_returns=table["gross"].sort_index(),
        costs=table["cost"].sort_index(),
        turnovers=table.set_index("origin")["turnover"].sort_index(),
        weights=pd.DataFrame(executed, index=pd.DatetimeIndex(table["origin"]), columns=assets),
    )


def run_models(weight_panels: dict[str, pd.DataFrame], realised: pd.DataFrame, mapping: pd.Series,
               *, cost_bps: float = 0.0, benchmark: str = "1/N",
               eligibility: pd.DataFrame | None = None,
               suspensions: pd.DataFrame | None = None,
               execution_mode: ExecutionMode | None = None,
               close_execution: CloseExecution | None = None) -> dict[str, BacktestResult]:
    """Backtest every model in the Part 3 weight file plus the 1/N benchmark."""
    origins = pd.DatetimeIndex(sorted(set().union(*(panel.index for panel in weight_panels.values()))))
    benchmark_weights = benchmark_targets(origins, list(realised.columns), eligibility)
    panels = {**weight_panels, benchmark: benchmark_weights}
    return {name: run_backtest(panel, realised, mapping, name=name, cost_bps=cost_bps,
                               suspensions=suspensions, execution_mode=execution_mode,
                               close_execution=close_execution)
            for name, panel in panels.items()}


def subperiod_performance(result: BacktestResult, windows: dict[str, tuple[str, str]],
                          risk_free=0.0, periods_per_year: int = 12) -> pd.DataFrame:
    """Performance metrics inside named date windows (inclusive)."""
    rows = {}
    for label, (start, end) in windows.items():
        window = result.returns.loc[start:end]
        if len(window) < 3:
            continue
        rows[label] = metric.summary(window, risk_free=risk_free, periods_per_year=periods_per_year)
    return pd.DataFrame(rows).T


DEFAULT_WINDOWS = {
    "2015 crash and aftermath": ("2015-01-01", "2015-12-31"),
    "2016-2017": ("2016-01-01", "2017-12-31"),
    "2018 de-risking": ("2018-01-01", "2018-12-31"),
    "2019-2020 rally": ("2019-01-01", "2020-12-31"),
    "2021-2022 drawdown": ("2021-01-01", "2022-12-31"),
    "2023-2024": ("2023-01-01", "2024-12-31"),
}
