"""Small dependency-free distribution summaries for delivery metrics."""
from __future__ import annotations

from dataclasses import dataclass
from math import floor
from statistics import fmean, median


@dataclass(frozen=True)
class DistributionSummary:
    count: int
    mean: float | None
    median: float | None
    p85: float | None
    minimum: float | None
    maximum: float | None


def percentile(values: list[float], percent: float) -> float | None:
    """Calculate an interpolated percentile for a finite numeric sample."""
    if not values:
        return None
    if not 0 <= percent <= 100:
        raise ValueError("Percentile must be between 0 and 100.")
    ordered = sorted(values)
    position = (len(ordered) - 1) * percent / 100
    lower = floor(position)
    upper = min(lower + 1, len(ordered) - 1)
    fraction = position - lower
    return ordered[lower] + (ordered[upper] - ordered[lower]) * fraction


def summarize_distribution(values: list[float]) -> DistributionSummary:
    if not values:
        return DistributionSummary(0, None, None, None, None, None)
    return DistributionSummary(
        count=len(values),
        mean=fmean(values),
        median=median(values),
        p85=percentile(values, 85),
        minimum=min(values),
        maximum=max(values),
    )
