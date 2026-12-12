import numpy as np
import pandas as pd
import pytest

from sta4020_project.part4 import cli, report
from sta4020_project.part4.diagnostics import forecast_promotion
from sta4020_project.pipeline import sample
from sta4020_project.shared.contracts import Paths


def test_sharpe_comparison_resamples_paired_excess_returns():
    months = pd.date_range("2020-01-31", periods=24, freq="ME")
    excess = pd.Series(np.tile([0.06, -0.03, 0.02], 8), index=months)
    risk_free = pd.Series(np.linspace(0.001, 0.03, 24), index=months)
    row = report.sharpe_comparison(2 * excess + risk_free, excess + risk_free, risk_free=risk_free)
    assert row["Sharpe difference"] == pytest.approx(0, abs=1e-12)
    for block in (3, 6, 12):
        assert row[f"Sharpe 95% CI low ({block}m)"] == pytest.approx(0, abs=1e-12)
        assert row[f"Sharpe 95% CI high ({block}m)"] == pytest.approx(0, abs=1e-12)


def test_sharpe_interval_requires_consecutive_months_and_multiple_blocks():
    months = pd.date_range("2020-01-31", periods=12, freq="ME")
    strategy = pd.Series(np.linspace(-0.04, 0.08, len(months)), index=months)
    base = strategy[::-1].set_axis(months)
    row = report.sharpe_comparison(strategy, base)
    assert np.isfinite(row["Sharpe 95% CI low (6m)"])
    assert np.isnan(row["Sharpe 95% CI low (12m)"])
    missing_month = strategy.drop(months[5])
    row = report.sharpe_comparison(missing_month, base)
    assert np.isnan(row["Sharpe 95% CI low (3m)"])


@pytest.fixture
def completed_report(tmp_path):
    out_dir = tmp_path / "part4_evaluation" / "reports" / "final"
    files = {
        "manifest.json": '{"tag": "final"}\n',
        "REPORT.md": "# Completed report\n",
        "tables/performance_summary.csv": "model,return\noriginal,0.1\n",
    }
    for name, content in files.items():
        path = out_dir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    yield out_dir

    existing = {
        path.relative_to(out_dir).as_posix() for path in out_dir.rglob("*") if path.is_file()
    }
    assert existing == files.keys()
    for name, content in files.items():
        assert (out_dir / name).read_text(encoding="utf-8") == content


def test_forecast_promotion_ignores_holdout_observations():
    dates = pd.date_range("2020-01-31", periods=48, freq="ME")
    indices = pd.DataFrame({"fm": 0.02, "extended": 0.03, "descriptor_coverage": 0.9}, index=dates)
    fm = pd.Series(np.tile([0.02, -0.01, 0.02], 16), index=dates)
    extended = fm + 0.005
    risk_free = pd.Series(0.0, index=dates)
    before = forecast_promotion(indices, 24, fm, extended, risk_free)
    indices.iloc[24:, :] = -1.0
    extended.iloc[24:] = -0.5
    after = forecast_promotion(indices, 24, fm, extended, risk_free)
    assert before["selected"] == "extended"
    assert after == before


def test_evaluate_cli_rejects_completed_report(completed_report):
    with pytest.raises(FileExistsError, match="contains a completed final run"):
        cli.main(["--out", str(completed_report)])


def test_sample_cli_rejects_completed_report(completed_report, tmp_path, monkeypatch):
    paths = Paths(root=tmp_path)
    monkeypatch.setattr(sample.contracts, "Paths", lambda: paths)
    monkeypatch.setattr(sample, "run_part3", lambda *_: tmp_path / "Portfolio_Weights.csv")

    with pytest.raises(FileExistsError, match="contains a completed final run"):
        sample.main(["--tag", "final"])


def test_report_writer_rejects_completed_report(completed_report):
    with pytest.raises(FileExistsError, match="contains a completed final run"):
        report.write_report({}, cli.BENCHMARK, completed_report)


def test_plot_rolling_sharpe_subtracts_risk_free(tmp_path, monkeypatch):
    from sta4020_project.part4.backtest import BacktestResult
    import matplotlib.axes

    months = pd.date_range("2020-01-31", periods=30, freq="ME")
    rf = pd.Series(np.linspace(0.001, 0.005, len(months)), index=months)
    excess = pd.Series(np.tile([0.02, -0.01, 0.015], 10), index=months)
    total = excess + rf
    zero = pd.Series(0.0, index=months)
    empty_w = pd.DataFrame(index=months)
    res_total = {"MVO": BacktestResult("MVO", total, total, zero, zero, empty_w)}
    res_excess = {"MVO": BacktestResult("MVO", excess, excess, zero, zero, empty_w)}

    plotted = []
    orig_plot = matplotlib.axes.Axes.plot

    def spy_plot(self, x, y, *args, **kwargs):
        plotted.append(np.asarray(y, dtype=float))
        return orig_plot(self, x, y, *args, **kwargs)

    monkeypatch.setattr(matplotlib.axes.Axes, "plot", spy_plot)
    report.plot_rolling_sharpe(res_total, tmp_path / "a.png", "1/N", window=12, risk_free=rf)
    report.plot_rolling_sharpe(res_excess, tmp_path / "b.png", "1/N", window=12, risk_free=0.0)
    assert len(plotted) == 2
    assert np.allclose(plotted[0], plotted[1], equal_nan=True, atol=1e-12)
