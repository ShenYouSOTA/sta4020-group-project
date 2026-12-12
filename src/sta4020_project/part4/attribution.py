"""Where the gap against 1/N comes from.

For one month with target weights w, equal weights e = 1/N, realised returns r
and the Part 1 forecast mu:

    r_p - r_ew = sum_i (w_i - e_i) * r_i

Because both weight vectors sum to one, the cross-sectional mean of r drops
out and the gap splits exactly into

    signal = sum_i (w_i - e_i) * (mu_i - mean(mu))      forecast capture
    timing = sum_i (w_i - e_i) * ((r_i - mean(r)) - (mu_i - mean(mu)))
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from ..shared.contracts import DATE


def decompose(weights: pd.DataFrame, expected: pd.DataFrame, realised: pd.DataFrame,
              mapping: pd.Series, *, benchmark_weights: pd.DataFrame | None = None,
              gross_returns: tuple[pd.Series, pd.Series] | None = None,
              execution: tuple[pd.DataFrame, pd.DataFrame] | None = None) -> pd.DataFrame:
    """Per-month gap decomposition for one model."""
    assets = list(realised.columns)
    rows = []
    for origin, target in mapping.items():
        if origin not in weights.index or target not in realised.index:
            continue
        w = weights.loc[origin].reindex(assets).to_numpy(dtype=float)
        mu = expected.loc[origin].reindex(assets).to_numpy(dtype=float)
        r = realised.loc[target].reindex(assets).to_numpy(dtype=float)
        equal = np.full(len(assets), 1.0 / len(assets))
        if benchmark_weights is not None:
            equal = benchmark_weights.loc[origin, assets].to_numpy(dtype=float)
        eligible = equal > 0
        if not eligible.any():
            eligible = np.ones(len(assets), dtype=bool)
        tilt = w - equal
        mu_centred = mu - mu[eligible].mean()
        portfolio, benchmark = (float(w @ r), float(equal @ r)) if gross_returns is None else (
            float(gross_returns[0].loc[target]), float(gross_returns[1].loc[target]))
        gap = portfolio - benchmark
        signal = float(tilt @ mu_centred)
        row = {
            "origin": origin,
            "realised_date": target,
            "portfolio": portfolio,
            "benchmark": benchmark,
            "gap": gap,
            "signal": signal,
            "forecast_residual": gap - signal,
            "forecast_dispersion": float(mu[eligible].std(ddof=1)),
            "realised_dispersion": float(r[eligible].std(ddof=1)),
        }
        if execution is not None:
            pre, post = execution[0].loc[origin, ["pre_trade_return", "post_trade_return"]]
            base_pre, base_post = execution[1].loc[origin, ["pre_trade_return", "post_trade_return"]]
            row["pre_trade_gap"] = pre - base_pre
            row["post_trade_gap"] = (1 + pre) * post - (1 + base_pre) * base_post
        rows.append(row)
    frame = pd.DataFrame(rows).set_index("realised_date").sort_index()
    if execution is not None and not np.allclose(
        frame["gap"], frame["pre_trade_gap"] + frame["post_trade_gap"], atol=1e-12,
    ):
        raise ValueError("ledger contributions do not reconcile with the gross return gap")
    return frame


def summarise(decomposition: pd.DataFrame, periods_per_year: int = 12) -> dict:
    """Average monthly contributions, annualised, and their share of the gap."""
    gap = decomposition["gap"].mean() * periods_per_year
    signal = decomposition["signal"].mean() * periods_per_year
    residual = decomposition["forecast_residual"].mean() * periods_per_year
    total = abs(signal) + abs(residual)
    summary = {
        "gap_annualized": gap,
        "signal_annualized": signal,
        "forecast_residual_annualized": residual,
        "signal_share": abs(signal) / total if total else float("nan"),
        "gap_hit_rate": float((decomposition["gap"] > 0).mean()),
        "mean_forecast_dispersion": float(decomposition["forecast_dispersion"].mean()),
        "mean_realised_dispersion": float(decomposition["realised_dispersion"].mean()),
    }
    if "pre_trade_gap" in decomposition:
        summary["pre_trade_gap_annualized"] = decomposition["pre_trade_gap"].mean() * periods_per_year
        summary["post_trade_gap_annualized"] = decomposition["post_trade_gap"].mean() * periods_per_year
    return summary


def weight_diagnostics(weights: pd.DataFrame, expected: pd.DataFrame,
                       mapping: pd.Series | None = None, *,
                       realized_turnover: pd.Series | None = None) -> pd.DataFrame:
    """Concentration, turnover and forecast alignment of one weight path."""
    assets = [column for column in weights.columns if column in expected.columns]
    rows = []
    previous = None
    for origin in weights.index:
        w = weights.loc[origin].reindex(assets).to_numpy(dtype=float)
        invested = float(w.sum())
        share = w / invested if invested > 0 else w
        hhi = float((share ** 2).sum())
        record = {
            "origin": origin,
            "hhi": hhi,
            "effective_n": 1.0 / hhi if hhi else 0.0,
            "max_weight": float(w.max()),
            "cash_weight": float(max(0.0, 1.0 - invested)),
            "non_zero": int((w > 1e-9).sum()),
            "turnover": float(0.5 * np.abs(w - previous).sum()) if previous is not None else float("nan"),
        }
        if realized_turnover is not None and origin in realized_turnover.index:
            record["realized_turnover"] = float(realized_turnover.loc[origin])
        if origin in expected.index:
            mu = expected.loc[origin].reindex(assets).to_numpy(dtype=float)
            if mu.std(ddof=1) > 0 and w.std(ddof=1) > 0:
                record["corr_weight_forecast"] = float(np.corrcoef(w, mu)[0, 1])
            else:
                record["corr_weight_forecast"] = float("nan")
        rows.append(record)
        previous = w
    frame = pd.DataFrame(rows).set_index("origin")
    frame.index.name = DATE
    return frame
