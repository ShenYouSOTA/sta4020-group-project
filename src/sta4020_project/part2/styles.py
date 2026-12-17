"""Construct and fit the eight-style Part 2 risk model (Implementation A)."""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pandas as pd
from risk_model.factor_model import RiskPanel, fit_factor_model
from risk_model.dynamic_risk import estimate_dynamic_variance
from risk_model.integration import compute_asset_covariance, rescale_covariance
from risk_model.stable_risk import estimate_factor_covariance

from ..shared.descriptors import descriptor_fields
from ..shared.market_data import monthly_panel, monthly_risk_free
from ..shared.tradability import DELISTED_ASSET, DELISTED_FROM, DEFAULT_DELISTINGS, active_mask

STYLES = {
    "size": ("mktcap",),
    "value": ("book_value_to_total_mktcap_mrq", "net_profit_to_total_mktcap_ttm"),
    "momentum": ("momentum_academic_252_21",),
    "reversal": ("momentum_21",),
    "residual_volatility": ("idios_vol_ff3_21",),
    "liquidity": ("turnover_252",),
    "quality": ("return_on_invested_capital_ttm", "gross_profit_to_asset_ttm", "accrual_to_asset_ttm"),
    "leverage": ("total_liab_to_total_asset_mrq",),
}

STYLE_FIELD_NAMES = tuple(sorted({field for components in STYLES.values() for field in components}))


def transform_component(frame: pd.DataFrame, *, log: bool, reverse: bool, standardize: bool) -> pd.DataFrame:
    frame = frame.where(np.isfinite(frame))
    if log:
        frame = np.log(frame.where(frame > 0))
    center = frame.median(axis=1)
    cutoff = frame.sub(center, axis=0).abs().median(axis=1) * (5 * 1.4826)
    # A zero MAD cannot estimate tail width.
    cutoff = cutoff.where(cutoff > 0, np.inf)
    frame = frame.clip(lower=center - cutoff, upper=center + cutoff, axis=0)
    if standardize:
        dispersion = frame.std(axis=1, ddof=1)
        frame = frame.sub(frame.mean(axis=1), axis=0).div(dispersion.where(dispersion > 0), axis=0)
    return -frame if reverse else frame


def build_styles(fields: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    styles = {}
    for name, fields_for_style in STYLES.items():
        components = [
            transform_component(
                fields[field],
                log=field in {"mktcap", "turnover_252"},
                reverse=field in {"momentum_21", "accrual_to_asset_ttm"},
                standardize=len(fields_for_style) > 1,
            )
            for field in fields_for_style
        ]
        styles[name] = pd.concat(components).groupby(level=0).mean()
    return styles


def load_risk_panel(data_dir, returns: pd.DataFrame, extracted_path=None):
    dates, assets = returns.index, returns.columns
    fields = descriptor_fields(data_dir, extracted_path, dates, assets, STYLE_FIELD_NAMES)
    caps = monthly_panel(pd.read_pickle(data_dir / "mcap.pkl"), dates, assets)
    observed = fields["mktcap"].notna()
    if not np.allclose(fields["mktcap"].to_numpy()[observed], caps.to_numpy()[observed], rtol=1e-6, atol=0):
        raise ValueError("descriptors['mktcap'] diverges from data/mcap.pkl beyond 1e-6")
    delisted = dates >= DELISTED_FROM
    if DELISTED_ASSET in assets:
        caps.loc[delisted, DELISTED_ASSET] = np.nan
        caps[DELISTED_ASSET] = caps[DELISTED_ASSET].ffill()
        for frame in fields.values():
            frame.loc[delisted, DELISTED_ASSET] = np.nan

    styles = build_styles(fields)
    if DELISTED_ASSET in assets:
        for style in styles.values():
            style[DELISTED_ASSET] = style[DELISTED_ASSET].ffill().where(delisted, style[DELISTED_ASSET])
    missing = {name: style.isna().mean(axis=1) for name, style in styles.items()}
    filled = [style.T.fillna(style.median(axis=1)).T.to_numpy() for style in styles.values()]

    risk_free = monthly_risk_free(data_dir / "risk_free.csv", dates)
    if not isinstance(risk_free, pd.Series):
        raise ValueError("valid daily risk-free data is required for the factor model")
    panel = RiskPanel(
        dates=dates.to_numpy(), asset_ids=assets.to_numpy(),
        returns=returns.sub(risk_free, axis=0).to_numpy(),
        style_values=np.stack(filled, axis=-1), style_ids=np.array(list(STYLES)),
        industry_membership=np.full(returns.shape, "Market"), industry_ids=np.array(["Market"]),
        market_caps=caps.to_numpy(),
    )
    return panel, pd.DataFrame(missing).rename_axis("Date")


def default_components(factors, residuals):
    """Apply the upstream defaults to the group's precomputed return histories."""
    # One constrained industry has identically zero return. Keep its slot for attribution.
    if not np.all(factors[:, 1] == 0):
        raise ValueError("expected the single constrained industry to have zero return")
    keep = np.arange(factors.shape[1]) != 1
    returns = factors[:, keep]
    stable = estimate_factor_covariance(returns)
    variance = estimate_dynamic_variance(returns).forecast_variance
    covariance = np.zeros((len(keep), len(keep)))
    covariance[np.ix_(keep, keep)] = rescale_covariance(stable, np.sqrt(variance))

    # Freeze exited names at their last pre-exit forecast. Never fit to padded returns.
    live = active_mask(residuals.index[-1:], residuals.columns).iloc[0].to_numpy()
    specific = np.empty(len(live))
    specific[live] = estimate_dynamic_variance(residuals.iloc[:, live].to_numpy()).forecast_variance
    for j in np.flatnonzero(~live):
        cutoff = DEFAULT_DELISTINGS[residuals.columns[j]]
        past = residuals.loc[residuals.index < cutoff].iloc[:, [j]]
        specific[j] = estimate_dynamic_variance(past.to_numpy()).forecast_variance.item()
    return covariance, specific


def factor_covariances(panel, origins):
    """Fit the fixed pool on each surviving cross-section, retaining pre-exit history."""
    dates = pd.DatetimeIndex(panel.dates)
    active = active_mask(dates, panel.asset_ids)
    factors = []
    residuals = pd.DataFrame(np.nan, index=dates[1:], columns=panel.asset_ids)
    for i, date in enumerate(dates[1:], 1):
        live = active.loc[date].to_numpy()
        rows = slice(i - 1, i + 1)
        result = fit_factor_model(replace(
            panel, dates=panel.dates[rows], asset_ids=panel.asset_ids[live],
            returns=panel.returns[rows, live], market_caps=panel.market_caps[rows, live],
            style_values=panel.style_values[rows, live],
            industry_membership=panel.industry_membership[rows, live],
        ))
        factors.append(result.factor_returns[0])
        residuals.iloc[i - 1, live] = result.residuals[0]
        if date in origins:
            covariance, specific = default_components(np.asarray(factors), residuals.iloc[:i])
            exposure = np.zeros((len(live), len(covariance)))
            exposure[live] = result.exposures[-1]
            yield compute_asset_covariance(exposure, covariance, specific)
