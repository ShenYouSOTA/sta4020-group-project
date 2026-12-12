import numpy as np
import pandas as pd
import pytest

from sta4020_project import attribution, contracts


def wide(values, dates, assets):
    return pd.DataFrame(values, index=pd.to_datetime(dates), columns=assets)


def test_gap_decomposes_exactly_into_signal_and_residual():
    assets = [f"s{i}" for i in range(4)]
    origins = pd.to_datetime(["2024-01-31", "2024-02-29"])
    expected = wide([[0.01, 0.02, 0.03, 0.04], [0.04, 0.03, 0.02, 0.01]], origins, assets)
    realised = wide([[0.02, 0.01, 0.05, 0.00], [0.01, 0.05, 0.00, 0.02]],
                    ["2024-02-29", "2024-03-29"], assets)
    weights = pd.DataFrame(
        [[0.4, 0.3, 0.2, 0.1], [0.1, 0.2, 0.3, 0.4]], index=origins, columns=assets)
    mapping = contracts.target_dates(weights.index, realised.index)
    frame = attribution.decompose(weights, expected, realised, mapping)
    assert np.allclose(frame["gap"], frame["signal"] + frame["forecast_residual"], atol=1e-12)


def test_equal_weight_has_no_gap_because_its_tilt_is_zero():
    assets = [f"s{i}" for i in range(4)]
    origins = pd.to_datetime(["2024-01-31"])
    expected = wide([[0.01, 0.02, 0.03, 0.04]], origins, assets)
    realised = wide([[0.02, 0.01, 0.05, 0.00]], ["2024-02-29"], assets)
    weights = pd.DataFrame([[0.25] * 4], index=origins, columns=assets)
    mapping = contracts.target_dates(weights.index, realised.index)
    frame = attribution.decompose(weights, expected, realised, mapping)
    assert frame["gap"].iloc[0] == pytest.approx(0.0, abs=1e-12)


def test_weight_diagnostics_are_one_row_per_origin():
    assets = [f"s{i}" for i in range(4)]
    origins = pd.to_datetime(["2024-01-31", "2024-02-29"])
    expected = wide([[0.01] * 4, [0.02] * 4], origins, assets)
    weights = pd.DataFrame([[0.25] * 4, [0.4, 0.3, 0.2, 0.1]], index=origins, columns=assets)
    mapping = contracts.target_dates(weights.index, pd.to_datetime(["2024-02-29", "2024-03-29"]))
    frame = attribution.weight_diagnostics(weights, expected, mapping)
    assert len(frame) == 2
    assert np.isnan(frame["turnover"].iloc[0])          # nothing traded before the first origin
    assert frame["turnover"].iloc[1] == pytest.approx(0.2)


def test_attribution_uses_the_benchmark_weights_on_eligible_assets():
    origin = pd.to_datetime(["2024-01-31"])
    target = pd.to_datetime(["2024-02-29"])
    assets = ["a", "b", "excluded"]
    expected = wide([[0.02, 0, 0.1]], origin, assets)
    realised = wide([[0.04, 0, 0.3]], target, assets)
    weights = wide([[1, 0, 0]], origin, assets)
    benchmark = wide([[0.5, 0.5, 0]], origin, assets)
    frame = attribution.decompose(weights, expected, realised, contracts.target_dates(origin, target),
                                  benchmark_weights=benchmark)
    assert frame.iloc[0]["benchmark"] == pytest.approx(0.02)
    assert frame.iloc[0]["gap"] == pytest.approx(0.02)


def test_execution_ledger_splits_gross_gap_at_the_fill():
    origins = pd.to_datetime(["2024-01-31"])
    outcomes = pd.to_datetime(["2024-02-29"])
    assets = ["A", "B"]
    targets = wide([[1.0, 0.0]], origins, assets)
    expected = wide([[0.05, 0.01]], origins, assets)
    realized = wide([[0.0, 0.0]], outcomes, assets)
    strategy = wide([[0.10, 0.20]], origins, ["pre_trade_return", "post_trade_return"])
    benchmark = wide([[0.05, 0.10]], origins, ["pre_trade_return", "post_trade_return"])
    gross = pd.Series([1.10 * 1.20 - 1], index=outcomes)
    baseline = pd.Series([1.05 * 1.10 - 1], index=outcomes)
    row = attribution.decompose(
        targets, expected, realized, contracts.target_dates(origins, outcomes),
        gross_returns=(gross, baseline), execution=(strategy, benchmark),
    ).iloc[0]
    assert row["pre_trade_gap"] == pytest.approx(0.05)
    assert row["post_trade_gap"] == pytest.approx(0.115)
    assert row["signal"] == pytest.approx(0.02)
    assert row["forecast_residual"] == pytest.approx(0.145)


def test_weight_diagnostics_preserves_cash_and_records_realized_turnover():
    assets = ["A", "B", "C"]
    origins = pd.to_datetime(["2024-01-31", "2024-02-29"])
    expected = wide([[0.01, 0.02, 0.03], [0.02, 0.01, 0.03]], origins, assets)
    weights = wide([[0.50, 0.30, 0.10], [0.40, 0.30, 0.25]], origins, assets)
    realized = pd.Series([0.90, 0.35], index=origins)
    frame = attribution.weight_diagnostics(weights, expected, realized_turnover=realized)
    assert frame["max_weight"].iloc[0] == pytest.approx(0.50)
    assert frame["cash_weight"].iloc[0] == pytest.approx(0.10)
    assert frame["cash_weight"].iloc[1] == pytest.approx(0.05)
    assert frame["realized_turnover"].iloc[0] == pytest.approx(0.90)
    assert frame["realized_turnover"].iloc[1] == pytest.approx(0.35)
