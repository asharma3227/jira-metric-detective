"""Aggregate completed workflow visits by status."""
from __future__ import annotations

from dataclasses import dataclass

from jira_metric_detective.analytics.periods import AnalysisPeriod
from jira_metric_detective.analytics.statistics import summarize_distribution
from jira_metric_detective.models import StatusInterval


@dataclass(frozen=True)
class StatusDurationSummary:
    status: str
    visits: int
    total_days: float
    mean_days: float | None
    median_days: float | None
    p85_days: float | None


def time_in_status(
    intervals: list[StatusInterval], period: AnalysisPeriod | None = None
) -> list[StatusDurationSummary]:
    """Summarize only closed, non-partial status visits.

    Open visits and unknown pre-history are intentionally omitted from duration
    statistics, avoiding a misleading bottleneck average.
    """
    values_by_status: dict[str, list[float]] = {}
    for interval in intervals:
        if not interval.is_complete or interval.is_partial or interval.duration_days is None:
            continue
        if period and (interval.exited_at is None or not period.contains(interval.exited_at)):
            continue
        values_by_status.setdefault(interval.status, []).append(interval.duration_days)
    return [
        StatusDurationSummary(
            status=status,
            visits=summary.count,
            total_days=sum(values),
            mean_days=summary.mean,
            median_days=summary.median,
            p85_days=summary.p85,
        )
        for status, values in sorted(values_by_status.items())
        if (summary := summarize_distribution(values)).count
    ]
