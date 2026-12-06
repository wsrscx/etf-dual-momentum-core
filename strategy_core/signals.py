from __future__ import annotations

import math
from collections.abc import Mapping

import pandas as pd

from .config import LIMIT_PCT, MOMENTUM_GROUPS, POOL
from .momentum import truncate_score, weighted_slope_v1


def score_series(series: pd.Series, period: int) -> float:
    values = series.dropna()
    if len(values) < period:
        return float("nan")
    return truncate_score(weighted_slope_v1(values.iloc[-period:].to_numpy()))


def score_panel(
    panel: pd.DataFrame,
    today: str | None = None,
) -> dict[str, dict[str, float]]:
    day = pd.Timestamp(today) if today is not None else panel.index.max()
    scores: dict[str, dict[str, float]] = {}
    for code in POOL:
        if code not in panel.columns:
            continue
        series = panel[code].loc[:day]
        scores[code] = {
            "score20": score_series(series, MOMENTUM_GROUPS[0]["period"]),
            "score26": score_series(series, MOMENTUM_GROUPS[1]["period"]),
        }
    return scores


def limit_hit(code: str, price: float, prev_close: float) -> bool:
    try:
        price = float(price)
        prev_close = float(prev_close)
    except (TypeError, ValueError):
        return True
    if price <= 0 or prev_close <= 0:
        return True
    limit = LIMIT_PCT.get(code, 0.10)
    change = price / prev_close - 1.0
    return change >= limit * 0.995 or change <= -limit * 0.995


def eligible(
    scores: Mapping[str, Mapping[str, float]],
    quotes: Mapping[str, Mapping[str, float]],
) -> list[tuple[str, float, float]]:
    ranked: list[tuple[str, float, float]] = []
    for code in POOL:
        quote = quotes.get(code)
        if not quote:
            continue
        if limit_hit(code, quote.get("price", 0.0), quote.get("prev_close", 0.0)):
            continue
        item = scores.get(code)
        if not item:
            continue
        score20 = item.get("score20", float("nan"))
        score26 = item.get("score26", float("nan"))
        if not (math.isfinite(score20) and math.isfinite(score26)):
            continue
        if not (MOMENTUM_GROUPS[0]["lower"] < score20 < MOMENTUM_GROUPS[0]["upper"]):
            continue
        if not (MOMENTUM_GROUPS[1]["lower"] < score26 < MOMENTUM_GROUPS[1]["upper"]):
            continue
        ranked.append((code, score20, score26))
    ranked.sort(key=lambda item: (-item[1], item[0]))
    return ranked


def select_target(
    panel: pd.DataFrame,
    quotes: Mapping[str, Mapping[str, float]],
    today: str | None = None,
) -> dict[str, object]:
    scores = score_panel(panel, today)
    ranked = eligible(scores, quotes)
    return {
        "scores": scores,
        "ranked": ranked,
        "target": ranked[0][0] if ranked else None,
    }
