from dataclasses import fields

import numpy as np
import pandas as pd
import pytest

from sta4020_project.part4.backtest import ranked_equal_weight, run_close_backtest
from sta4020_project.shared.execution_calendar import CloseExecution, load_close_execution


def execution_inputs():
    origins = pd.DatetimeIndex(["2023-12-31", "2024-01-31"])
    assets = ["A", "B"]
    dates = pd.DataFrame({
        "DecisionClose": pd.to_datetime(["2023-12-29", "2024-01-31"]),
        "ExecutionClose": pd.to_datetime(["2024-01-02", "2024-02-01"]),
        "ValuationClose": pd.to_datetime(["2024-01-31", "2024-02-29"]),
        "RealisationMonth": pd.to_datetime(["2024-01-31", "2024-02-29"]),
    }, index=origins)
    before = pd.DataFrame([[1.5, 1.0], [1.2, 1.4]], index=origins, columns=assets)
    after = pd.DataFrame([[1.1, 1.0], [1.0, 1.3]], index=origins, columns=assets)
    flags = pd.DataFrame(False, index=origins, columns=assets)
    return CloseExecution(dates, before, after, flags.copy(), flags.copy(), flags.copy())


def test_ranked_targets_exclude_ineligible_names_and_break_ties_by_ticker():
    scores = pd.DataFrame({"D": [1.0], "C": [9.0], "A": [1.0], "B": [1.0]})
    eligible = pd.DataFrame({"D": [True], "C": [False], "A": [True], "B": [True]})
    assert ranked_equal_weight(scores, eligible, 2).iloc[0].to_dict() == {
        "A": 0.5, "B": 0.5, "C": 0.0, "D": 0.0,
    }


def test_delayed_fills_split_monthly_return_and_charge_traded_notional():
    execution = execution_inputs()
    weights = pd.DataFrame([[1.0, 0.0], [0.0, 1.0]],
                           index=execution.dates.index, columns=["A", "B"])
    result = run_close_backtest(weights, execution, cost_bps=10)
    np.testing.assert_allclose(result.gross_returns, [0.1, 1.2 * 1.3 - 1])
    np.testing.assert_allclose(result.turnovers, [1 / 1.001, 2 / 1.001])
    np.testing.assert_allclose(result.costs, result.turnovers.to_numpy() * 0.001)
    np.testing.assert_allclose(
        result.returns, (1 + result.gross_returns) * (1 - result.costs) - 1)
    assert result.execution["pre_trade_return"].iloc[0] == pytest.approx(0.0)
    assert result.execution["pre_trade_return"].iloc[1] == pytest.approx(0.2)
    assert result.execution["post_trade_return"].iloc[1] == pytest.approx(0.3)

    # Later execution data changes later fills, never the first month's path.
    execution.blocked.iloc[1, 1] = True
    execution.after_growth.iloc[1, 1] = 3.0
    changed = run_close_backtest(weights, execution, cost_bps=10)
    pd.testing.assert_series_equal(result.execution.iloc[0], changed.execution.iloc[0])
    assert changed.weights.iloc[1, 1] == 0.0


def test_missing_quote_freezes_shares_and_keeps_unfilled_target_in_cash():
    execution = execution_inputs()
    weights = pd.DataFrame([[0.5, 0.5], [0.0, 1.0]],
                           index=execution.dates.index, columns=["A", "B"])
    execution.blocked.iloc[0, 1] = True
    execution.blocked.iloc[1, 0] = True
    result = run_close_backtest(weights, execution)
    assert result.weights.iloc[0, 1] == 0.0
    assert result.execution["cash_weight"].iloc[0] == pytest.approx(0.5)
    expected_frozen = (0.5 * 1.1 * 1.2) / (0.5 * 1.1 * 1.2 + 0.5)
    assert result.weights.iloc[1, 0] == pytest.approx(expected_frozen)
    assert result.turnovers.iloc[1] == pytest.approx(1 - expected_frozen)


def test_freezing_a_position_at_its_target_does_not_create_turnover():
    execution = execution_inputs()
    execution.before_growth.iloc[:, :] = 1.0
    execution.after_growth.iloc[:, :] = 1.0
    execution.blocked.iloc[1, 0] = True
    weights = pd.DataFrame(0.5, index=execution.dates.index, columns=["A", "B"])
    result = run_close_backtest(weights, execution, cost_bps=10)
    np.testing.assert_allclose(result.weights.iloc[1], [0.5, 0.5])
    assert result.turnovers.iloc[1] == pytest.approx(0.0)
    assert result.execution["cash_weight"].iloc[1] == pytest.approx(0.0)


def test_adaptive_target_uses_month_end_holdings_before_seeing_next_fill():
    initial = execution_inputs()
    third_origin = pd.Timestamp("2024-02-29")
    frames = {}
    for field in fields(initial):
        frame = getattr(initial, field.name)
        frames[field.name] = pd.concat([frame, frame.iloc[[-1]].set_axis([third_origin])])
    execution = CloseExecution(**frames)
    execution.dates.loc[third_origin] = pd.to_datetime([
        "2024-02-29", "2024-03-01", "2024-03-28", "2024-03-31",
    ])
    execution.blocked.iloc[0, 1] = True
    execution.blocked.iloc[1, 0] = True

    def run():
        decisions = {}

        def choose(origin, stock, cash):
            target = pd.Series([0.5, 0.5], index=stock.index)
            if decisions:
                target.loc["A"] = stock["A"]
                target.loc["B"] = 1 - stock["A"]
            decisions[origin] = (stock, cash, target)
            return target

        result = run_close_backtest(choose, execution)
        return list(decisions.values()), result

    decisions, result = run()
    np.testing.assert_array_equal(decisions[0][0], [0, 0])
    assert decisions[0][1] == 1.0
    np.testing.assert_allclose(decisions[1][0], [11 / 21, 0.0])
    assert decisions[1][1] == pytest.approx(10 / 21)
    assert result.weights.iloc[1, 0] == pytest.approx(1.32 / 2.32)
    assert decisions[2][0]["A"] > 0.0  # The next decision still sees the frozen position.

    execution.before_growth.iloc[1, 0] = 2.0
    execution.blocked.iloc[1, 0] = False
    execution.blocked.iloc[1, 1] = True
    changed, changed_result = run()
    pd.testing.assert_series_equal(changed[1][2], decisions[1][2])
    assert changed_result.weights.iloc[1, 1] == 0.0
    assert result.weights.iloc[1, 1] > 0.0
    assert changed[2][0]["B"] == 0.0
    assert decisions[2][0]["B"] > 0.0


def test_new_blacklist_blocks_purchase_and_delisting_settles_outside_turnover():
    execution = execution_inputs()
    weights = pd.DataFrame([[1.0, 0.0], [0.0, 1.0]],
                           index=execution.dates.index, columns=["A", "B"])
    execution.blocked.iloc[1, 0] = True
    execution.settlement.iloc[1, 0] = True
    execution.buy_blocked.iloc[1, 1] = True
    result = run_close_backtest(weights, execution, cost_bps=10)
    assert result.execution["settlement_weight"].iloc[1] == pytest.approx(1.0)
    assert result.execution["cash_weight"].iloc[1] == pytest.approx(1.0)
    assert result.gross_returns.iloc[1] == pytest.approx(0.2)
    assert result.turnovers.iloc[1] == 0.0
    assert result.costs.iloc[1] == 0.0


def test_close_loader_carries_stale_mark_without_enabling_a_fill(tmp_path):
    h5py = pytest.importorskip("h5py")
    days = pd.DatetimeIndex(["2023-12-29", "2024-01-02", "2024-01-31"])
    origin = pd.DatetimeIndex(["2023-12-31"])
    with h5py.File(tmp_path / "price.h5", "w") as file:
        prices = file.create_group("price")
        prices.create_dataset("axis0", data=[b"A", b"B"])
        prices.create_dataset("axis1", data=days.as_unit("ns").asi8)
        prices.create_dataset("block0_values", data=[[10.0, 10.0], [np.nan, 12.0], [11.0, 9.0]])
    pd.DataFrame(index=pd.MultiIndex.from_tuples([], names=["date", "asset"])).to_pickle(
        tmp_path / "UNTRADABLE.pkl")
    pd.DataFrame(index=pd.MultiIndex.from_tuples([(days[1], "B")], names=["date", "asset"])).to_pickle(
        tmp_path / "BLACKLIST.pkl")

    execution = load_close_execution(tmp_path, origin, ["B", "A"])

    assert execution.dates["ExecutionClose"].iloc[0] == days[1]
    assert execution.blocked.iloc[0].to_dict() == {"B": False, "A": True}
    assert execution.buy_blocked.iloc[0].to_dict() == {"B": True, "A": False}
    np.testing.assert_allclose(execution.before_growth.iloc[0], [1.2, 1.0])
    np.testing.assert_allclose(execution.after_growth.iloc[0], [0.75, 1.1])
