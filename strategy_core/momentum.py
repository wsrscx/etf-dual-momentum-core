from __future__ import annotations

import numpy as np
import pandas as pd


def weighted_slope_v1(prices: np.ndarray | list[float]) -> float:
    p = np.asarray(prices, dtype=float)
    n = len(p)
    if n < 2 or not np.isfinite(p).all() or (p <= 0).any():
        return np.nan
    y = np.log(p)
    x = np.arange(n, dtype=float)
    w = np.linspace(1.0, 2.0, n)
    slope, intercept = np.polyfit(x, y, 1, w=w)
    y_pred = slope * x + intercept
    ss_res = float(np.sum(w * (y - y_pred) ** 2))
    ss_tot = float(np.sum(w * (y - y.mean()) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    annualised = np.exp(slope * 250.0) - 1.0
    return float(annualised * r2)


def truncate_score(score: float, digits: int = 4) -> float:
    if not np.isfinite(score):
        return np.nan
    factor = 10 ** digits
    return int(score * factor) / factor


def score_matrix(prices: pd.DataFrame, period: int) -> pd.DataFrame:
    out = pd.DataFrame(index=prices.index, columns=prices.columns, dtype=float)
    values = prices.to_numpy(dtype=float)
    n_dates, n_codes = values.shape
    all_rows = np.arange(n_dates)
    for j in range(n_codes):
        col = values[:, j]
        valid_idx = np.flatnonzero(~np.isnan(col))
        if len(valid_idx) < period:
            continue
        pos = np.searchsorted(valid_idx, all_rows, side="right") - 1
        for i in range(n_dates):
            k = pos[i]
            if k + 1 < period:
                continue
            window_idx = valid_idx[k - period + 1:k + 1]
            out.iat[i, j] = truncate_score(weighted_slope_v1(col[window_idx]))
    return out
