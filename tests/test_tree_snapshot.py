"""Check published tree results without loading the raw market data."""
import hashlib
import json

import numpy as np
import pandas as pd

from sta4020_project.shared.contracts import project_root, read_weights, read_wide, weights_to_wide

ROOT = project_root()
INPUTS = ROOT / "artifacts/part1/tree"
REPORT = ROOT / "part4_evaluation/reports/tree"


def test_tree_inputs_match_run_and_use_a_separate_universe():
    run = json.loads((REPORT / "tree_run.json").read_text())
    assert run["fixed_pool"] == run["forecast"] == "Regression Tree"
    for name in ("P1_Candidate_Universe.csv", "P1_Expected_Returns.csv", "Actual_Returns.csv"):
        path = INPUTS / name
        expected_hash = run["inputs"][path.relative_to(ROOT).as_posix()]["sha256"]
        assert hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == expected_hash
    pool = pd.read_csv(INPUTS / "P1_Candidate_Universe.csv")
    linear = pd.read_csv(INPUTS.parent / "P1_Candidate_Universe.csv")
    assert len(set(pool.Asset) & set(linear.Asset)) == 13
    forecast = read_wide(INPUTS / "P1_Expected_Returns.csv")
    actual = read_wide(INPUTS / "Actual_Returns.csv")
    assert forecast.shape == actual.shape == (116, 50)
    assert forecast.columns.tolist() == actual.columns.tolist() == pool.Asset.tolist()
    assert (forecast.index + pd.offsets.MonthEnd()).equals(actual.index)


def test_tree_weights_and_realised_performance():
    forecast = read_wide(INPUTS / "P1_Expected_Returns.csv")
    weights = weights_to_wide(read_weights(ROOT / "artifacts/part3/tree/Portfolio_Weights.csv"))
    assert len(weights) == 5
    for panel in weights.values():
        assert set(panel.columns) == set(forecast.columns)
        assert panel.index.equals(forecast.index)
        assert panel.min().min() >= -1e-10 and panel.max().max() <= 0.10 + 1e-9
        np.testing.assert_allclose(panel.sum(axis=1), 1)
    returns = pd.read_csv(REPORT / "tables/oos_returns.csv", index_col=0, parse_dates=True)
    summary = pd.read_csv(REPORT / "tables/performance_summary.csv", index_col=0)
    assert returns.index.equals(forecast.index + pd.offsets.MonthEnd())
    assert set(returns.columns) == set(weights) | {"1/N"}
    assert np.isfinite(returns.to_numpy()).all()
    cagr = (1 + returns).prod() ** (12 / len(returns)) - 1
    np.testing.assert_allclose(cagr, summary.loc[cagr.index, "Annualized return"])


def test_tree_branch_defaults_and_exit_dates():
    from sta4020_project.pipeline.sample import load_part3_module
    from sta4020_project.shared.contracts import Paths, resolve_expected_returns
    from sta4020_project.shared.tradability import TREE_EXITS
    from sta4020_project.part4.cli import build_parser

    paths = Paths()
    part3 = load_part3_module(ROOT).build_parser().parse_args([])
    part4 = build_parser().parse_args([])
    assert paths.universe == INPUTS / "P1_Candidate_Universe.csv"
    assert resolve_expected_returns() == part3.expected == INPUTS / "P1_Expected_Returns.csv"
    assert part3.actual == part4.actual == INPUTS / "Actual_Returns.csv"
    assert part3.covariance == ROOT / "artifacts/part2/tree/P2_Covariance.csv"
    assert part4.weights == ROOT / "artifacts/part3/tree/Portfolio_Weights.csv"
    assert part3.output_dir != part4.weights.parent
    exits = pd.read_csv(REPORT / "tables/terminal_quote_proxy.csv", parse_dates=["ExcludeFrom"])
    assert exits.set_index("Asset").ExcludeFrom.to_dict() == TREE_EXITS


def test_tree_report_is_protected():
    import pytest
    from sta4020_project.part4.report import reject_finalized_report

    with pytest.raises(FileExistsError):
        reject_finalized_report(REPORT)
