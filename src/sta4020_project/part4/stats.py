"""Paired circular block bootstrap, Memmel and Newey-West inference."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .metrics import PERIODS_PER_YEAR

SHARPE_BLOCKS = (6, 3, 12)
BOOTSTRAP_DRAWS = 4000


def _aligned(a, b) -> tuple[np.ndarray, np.ndarray]:
    left = pd.Series(a, dtype=float)
    right = pd.Series(b, dtype=float)
    frame = pd.concat([left.rename("a"), right.rename("b")], axis=1, join="inner").dropna()
    if len(frame) < 3:
        raise ValueError("need at least three overlapping observations")
    return frame["a"].to_numpy(), frame["b"].to_numpy()


def _erf(value: float) -> float:
    """Abramowitz-Stegun 7.1.26; avoids a SciPy dependency for a p-value."""
    sign = -1.0 if value < 0 else 1.0
    x = abs(value)
    t = 1.0 / (1.0 + 0.3275911 * x)
    poly = t * (0.254829592 + t * (-0.284496736 + t * (1.421413741 + t * (-1.453152027 + t * 1.061405429))))
    return sign * (1.0 - poly * np.exp(-x * x))


def _normal_cdf(value: float) -> float:
    return 0.5 * (1.0 + _erf(value / np.sqrt(2.0)))


def _two_sided_p(statistic: float) -> float:
    return float(2.0 * (1.0 - _normal_cdf(abs(statistic)))) if np.isfinite(statistic) else float("nan")


def sharpe_difference_test(returns_a, returns_b, periods_per_year: int = PERIODS_PER_YEAR) -> dict:
    """H0: SR(a) == SR(b), Memmel (2003) corrected Jobson-Korkie statistic."""
    a, b = _aligned(returns_a, returns_b)
    n = len(a)
    sr_a, sr_b = _sharpe_by_column(np.column_stack((a, b)))
    rho = float(np.corrcoef(a, b)[0, 1]) if np.isfinite([sr_a, sr_b]).all() else np.nan
    variance = (2.0 - 2.0 * rho + 0.5 * (sr_a ** 2 + sr_b ** 2) - sr_a * sr_b * rho ** 2) / n
    statistic = float((sr_a - sr_b) / np.sqrt(variance)) if variance > 0 else float("nan")
    scale = np.sqrt(periods_per_year)
    return {
        "sharpe_a": float(sr_a * scale),
        "sharpe_b": float(sr_b * scale),
        "difference": float((sr_a - sr_b) * scale),
        "z_statistic": statistic,
        "p_value": _two_sided_p(statistic),
        "n": n,
    }


def _sharpe_by_column(samples: np.ndarray) -> np.ndarray:
    means = samples.mean(axis=-2)
    deviations = samples.std(axis=-2, ddof=1)
    return np.divide(means, deviations, out=np.full_like(means, np.nan),
                     where=deviations >= 1e-15)


def _circular_indices(starts: np.ndarray, block: int, n: int) -> np.ndarray:
    blocks = (starts[..., None] + np.arange(block)) % n
    return blocks.reshape(*starts.shape[:-1], -1)[..., :n]


def paired_sharpe_bootstrap(excess_a, excess_b, *, periods_per_year: int = PERIODS_PER_YEAR,
                            blocks=SHARPE_BLOCKS, n_boot: int = BOOTSTRAP_DRAWS,
                            seed: int = 0) -> dict[int, tuple[float, float]]:
    """Percentile intervals for annualized Sharpe(a) minus Sharpe(b).

    Each row represents the two excess returns for the same month. Circular
    blocks are drawn jointly, with the concatenated sample truncated to n.
    Intervals are unavailable for gaps, degenerate Sharpe ratios, or fewer
    than two blocks of observations.
    """
    if n_boot < 1 or any(block < 1 for block in blocks):
        raise ValueError("bootstrap draws and block lengths must be positive")
    paired = pd.concat([excess_a, excess_b], axis=1, join="inner").dropna().sort_index()
    n = len(paired)
    months = paired.index
    if isinstance(months, pd.DatetimeIndex):
        months = months.to_period("M")
    consecutive = not isinstance(months, pd.PeriodIndex) or (
        months.is_unique and (n == 0 or months[-1].ordinal - months[0].ordinal == n - 1)
    )
    values = paired.to_numpy(dtype=float)
    if not np.isfinite(values).all():
        raise ValueError("nonfinite paired excess returns")
    intervals = dict.fromkeys(blocks, (np.nan, np.nan))
    if not consecutive or n < 2 or not np.isfinite(_sharpe_by_column(values)).all():
        return intervals
    generator = np.random.default_rng(seed)
    for block in blocks:
        if n < 2 * block:
            continue
        starts = generator.integers(0, n, size=(n_boot, (n + block - 1) // block))
        sampled = values[_circular_indices(starts, block, n)]
        sharpes = _sharpe_by_column(sampled)
        differences = (sharpes[:, 0] - sharpes[:, 1]) * np.sqrt(periods_per_year)
        valid = differences[np.isfinite(differences)]
        if valid.size:
            low, high = np.percentile(valid, [2.5, 97.5])
            intervals[block] = (float(low), float(high))
    return intervals


def circular_block_bootstrap_mean(returns, n_boot: int = 4000, block: int = 6, seed: int = 0) -> dict:
    """Percentile interval for the mean return and for the Sharpe ratio."""
    series = pd.Series(returns, dtype=float).dropna().to_numpy()
    n = len(series)
    if n < block + 1:
        raise ValueError("series shorter than one bootstrap block")
    generator = np.random.default_rng(seed)
    means = np.empty(n_boot)
    sharpes = np.empty(n_boot)
    blocks_needed = int(np.ceil(n / block))
    for i in range(n_boot):
        starts = generator.integers(0, n, size=blocks_needed)
        index = _circular_indices(starts, block, n)
        sample = series[index]
        means[i] = sample.mean()
        deviation = sample.std(ddof=1)
        sharpes[i] = np.nan if deviation < 1e-15 else sample.mean() / deviation
    deviation = series.std(ddof=1)
    valid = sharpes[~np.isnan(sharpes)]
    sharpe_ci = np.percentile(valid, [2.5, 97.5]) if len(valid) else [np.nan, np.nan]
    return {
        "mean": float(series.mean()),
        "mean_ci": [float(x) for x in np.percentile(means, [2.5, 97.5])],
        "sharpe": float(series.mean() / deviation) * np.sqrt(PERIODS_PER_YEAR)
        if deviation >= 1e-15 else float("nan"),
        "sharpe_ci": [float(x) * np.sqrt(PERIODS_PER_YEAR) for x in sharpe_ci],
        "n_boot": n_boot,
        "block": block,
    }


def newey_west_tstat(values, lags: int | None = None) -> dict:
    """t-statistic of the mean with a Newey-West standard error."""
    series = pd.Series(values, dtype=float).dropna().to_numpy()
    n = len(series)
    if n < 3:
        raise ValueError("need at least three observations")
    lags = int(np.floor(4 * (n / 100.0) ** (2.0 / 9.0))) if lags is None else int(lags)
    demeaned = series - series.mean()
    long_run = float((demeaned ** 2).mean())
    for lag in range(1, min(lags, n - 1) + 1):
        weight = 1.0 - lag / (lags + 1.0)
        long_run += 2.0 * weight * float((demeaned[lag:] * demeaned[:-lag]).sum() / n)
    long_run = max(long_run, 0.0)
    standard_error = float(np.sqrt(long_run / n))
    statistic = float(series.mean() / standard_error) if standard_error > 0 else float("nan")
    return {
        "mean": float(series.mean()),
        "se": standard_error,
        "t_statistic": statistic,
        "p_value": _two_sided_p(statistic),
        "lags": lags,
        "n": n,
    }


def hac_regression(design, response):
    """OLS coefficients, residuals and a Bartlett Newey-West covariance."""
    coefficients, *_ = np.linalg.lstsq(design, response, rcond=None)
    residuals = response - design @ coefficients
    n, k = design.shape
    if n <= k:
        raise ValueError("not enough observations for a regression")
    lags = int(np.floor(4 * (n / 100.0) ** (2.0 / 9.0)))
    bread = np.linalg.inv(design.T @ design)
    meat = np.zeros((k, k))
    for lag in range(0, min(lags, n - 1) + 1):
        weight = 1.0 - lag / (lags + 1.0)
        if lag == 0:
            weighted = design * residuals[:, None]
            moment = weighted.T @ weighted
        else:
            left = design[lag:] * residuals[lag:, None]
            right = design[:-lag] * residuals[:-lag, None]
            moment = left.T @ right
            moment = moment + moment.T
        meat += weight * moment
    covariance = bread @ meat @ bread
    return coefficients, residuals, covariance


def alpha_vs_benchmark(returns, benchmark, periods_per_year: int = PERIODS_PER_YEAR) -> dict:
    """Jensen's alpha on the benchmark, with a Newey-West t-statistic."""
    a, b = _aligned(returns, benchmark)
    design = np.column_stack([np.ones_like(b), b])
    coefficients, residuals, covariance = hac_regression(design, a)
    standard_error = float(np.sqrt(covariance[0, 0]))
    alpha = float(coefficients[0])
    return {
        "alpha_period": alpha,
        "alpha_annualized": float((1.0 + alpha) ** periods_per_year - 1.0),
        "t_statistic": float(alpha / standard_error) if standard_error > 0 else float("nan"),
        "beta": float(coefficients[1]),
        "r_squared": float(1.0 - residuals.var(ddof=1) / a.var(ddof=1)),
        "n": len(a),
    }
