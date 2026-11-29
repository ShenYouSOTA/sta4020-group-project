"""Daily close prices and trading restrictions for delayed monthly execution."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from .tradability import active_mask


@dataclass(frozen=True)
class CloseExecution:
    """All frames are indexed by decision month and use the same asset columns."""

    dates: pd.DataFrame
    before_growth: pd.DataFrame
    after_growth: pd.DataFrame
    blocked: pd.DataFrame
    buy_blocked: pd.DataFrame
    settlement: pd.DataFrame


def load_close_execution(data: Path, origins: pd.DatetimeIndex,
                         assets: list[str]) -> CloseExecution:
    """Use the next month's first session for execution and its last for valuation."""
    import h5py

    months = origins.to_period("M")
    if months.empty or not months.equals(pd.period_range(months[0], periods=len(months), freq="M")):
        raise ValueError("delayed close execution requires consecutive monthly decision dates")

    with h5py.File(data / "price.h5") as file:
        prices = file["price"]
        days = pd.DatetimeIndex(prices["axis1"][:])
        columns = pd.Index(prices["axis0"].asstr()[:])
        positions = columns.get_indexer(assets)
        if (positions < 0).any():
            raise ValueError(f"missing daily close series for {list(np.asarray(assets)[positions < 0])}")
        if not days.is_monotonic_increasing or not days.is_unique:
            raise ValueError("daily close calendar must be increasing and unique")
        order = np.argsort(positions)
        end = days.searchsorted((months[-1] + 1).end_time, side="right")
        raw = pd.DataFrame(prices["block0_values"][:end, positions[order]],
                           index=days[:end], columns=np.asarray(assets)[order])[assets]

    calendar = pd.Series(days, index=days.to_period("M")).groupby(level=0)
    decision = calendar.last().reindex(months)
    execution = calendar.first().reindex(months + 1)
    valuation = calendar.last().reindex(months + 1)
    dates = pd.DataFrame({
        "DecisionClose": decision.to_numpy(),
        "ExecutionClose": execution.to_numpy(),
        "ValuationClose": valuation.to_numpy(),
        "RealisationMonth": (months + 1).to_timestamp(how="end").normalize(),
    }, index=origins)
    if dates.isna().any().any():
        raise ValueError("daily close calendar does not cover decision, execution and valuation dates")

    raw = raw.where(np.isfinite(raw) & (raw > 0))
    marks = raw.ffill()

    def at(frame, column):
        return frame.loc[dates[column]].set_axis(origins)

    def flags(filename):
        pairs = pd.MultiIndex.from_product([dates["ExecutionClose"], assets], names=["date", "asset"])
        flagged = pairs.isin(pd.read_pickle(data / filename).index)
        return pd.DataFrame(flagged.reshape(len(origins), len(assets)), index=origins, columns=assets)

    before = at(marks, "DecisionClose")
    fill_mark = at(marks, "ExecutionClose")
    end_mark = at(marks, "ValuationClose")
    inactive = ~active_mask(origins, assets)
    return CloseExecution(
        dates, fill_mark / before, end_mark / fill_mark,
        at(raw, "ExecutionClose").isna() | flags("UNTRADABLE.pkl") | inactive,
        flags("BLACKLIST.pkl") | inactive,
        inactive & ~inactive.shift(fill_value=False),
    )
