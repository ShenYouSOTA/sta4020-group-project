from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from sta4020_project.part2.risk import sample_covariances


def test_default_risk_forecasts_preserve_industry_slot_and_freeze_exits():
    pytest.importorskip("risk_model")
    from risk_model.dynamic_risk import estimate_dynamic_variance
    from risk_model.integration import rescale_covariance
    from risk_model.stable_risk import estimate_factor_covariance
    from sta4020_project.part2.styles import default_components

    rng = np.random.default_rng(8)
    dates = pd.date_range("2020-01", periods=44, freq="ME")
    factors = rng.normal(0, .02, (44, 4))
    factors[:, 1] = 0
    residuals = pd.DataFrame(rng.normal(0, .03, (44, 2)), index=dates,
                             columns=["active", "300330.SZ"])
    residuals.loc["2023-05":, "300330.SZ"] = np.nan
    covariance, specific = default_components(factors, residuals)

    keep = [0, 2, 3]
    returns = factors[:, keep]
    variances = estimate_dynamic_variance(returns).forecast_variance
    expected = rescale_covariance(estimate_factor_covariance(returns), np.sqrt(variances))
    np.testing.assert_allclose(covariance[np.ix_(keep, keep)], expected)
    np.testing.assert_array_equal(covariance[1], 0)
    np.testing.assert_array_equal(covariance[:, 1], 0)
    for i, asset in enumerate(residuals):
        history = residuals[[asset]].dropna().to_numpy()
        result = estimate_dynamic_variance(history)
        np.testing.assert_allclose(specific[i], result.forecast_variance.item())


def test_sample_covariance_freezes_delisted_risk():
    dates = pd.date_range("2023-02-01", periods=5, freq="ME")
    returns = pd.DataFrame({"300330.SZ": [.1, .2, -.3, .4, 0], "active": [.3, -.1, .2, .4, .5]},
                           index=dates)
    first, second = sample_covariances(returns, dates[-2:])
    assert first[0, 0] == second[0, 0] == pytest.approx(returns.iloc[:3, 0].var())
    assert second[0, 1] == second[1, 0] == 0
    assert second[1, 1] == pytest.approx(returns["active"].var())


def test_factor_covariance_ignores_future_rows():
    factor_model = pytest.importorskip("risk_model.factor_model")
    from sta4020_project.part2.styles import factor_covariances

    rng = np.random.default_rng(42)
    dates = pd.date_range("2022-01-01", periods=20, freq="ME")
    returns = rng.normal(0, .05, (20, 15))
    styles = rng.normal(size=(20, 15, 2))
    panel = factor_model.RiskPanel(
        dates.to_numpy(), np.array(["300330.SZ"] + [f"S{i}" for i in range(14)]),
        returns, styles, np.array(["size", "value"]),
        np.full(returns.shape, "Market"), np.array(["Market"]), np.ones(returns.shape),
    )
    for index in (8, 17):
        future_returns, future_styles = returns.copy(), styles.copy()
        future_returns[index + 1:] *= 10
        future_styles[index + 1:] *= -10
        changed = replace(panel, returns=future_returns, style_values=future_styles)
        origin = dates[[index]]
        np.testing.assert_allclose(next(factor_covariances(changed, origin)),
                                   next(factor_covariances(panel, origin)))


def test_broad_forecast_ignores_next_realization_and_future_styles():
    pytest.importorskip("risk_model.factor_model")
    from sta4020_project.part2.broad_risk import estimate_history, forecast_components

    rng = np.random.default_rng(42)
    dates = pd.date_range("2008-01-01", periods=12, freq="ME")
    assets = pd.Index([f"S{i}" for i in range(120)])
    returns = pd.DataFrame(rng.normal(size=(12, 120)), index=dates, columns=assets)
    caps = pd.DataFrame(1.0, index=dates, columns=assets)
    size = pd.DataFrame(rng.normal(size=(12, 120)), index=dates, columns=assets)
    args = (assets[:50], dates[2])
    history = estimate_history(returns, caps, {"size": size}, *args)
    perturbed = returns.copy()
    perturbed.iloc[8:, :20] = np.nan
    altered = size.copy()
    altered.iloc[8:] *= -10
    changed = estimate_history(perturbed, caps, {"size": altered}, *args)
    for old, new in zip(next(forecast_components(history, dates[[7]])),
                        next(forecast_components(changed, dates[[7]])), strict=True):
        np.testing.assert_allclose(old, new)
    pd.testing.assert_series_equal(
        history.coverage.iloc[7][["Formation", "Realization"]],
        pd.Series([dates[7], dates[8]], index=["Formation", "Realization"], name=7, dtype=object),
    )
