"""Weekly reopen patterns derived from observed status transitions."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta

from jira_metric_detective.analytics.periods import AnalysisPeriod
from jira_metric_detective.analytics.throughput import week_start
from jira_metric_detective.models import IssueEvent


@dataclass(frozen=True)
class WeeklyReopenTrend:
    week_start: datetime
    reopened_count: int
    completed_count: int
    reopen_rate_percent: float | None
    issue_keys: tuple[str, ...]


def weekly_reopen_trend(
    events: list[IssueEvent], period: AnalysisPeriod, done_statuses: frozenset[str]
) -> list[WeeklyReopenTrend]:
    """Compare unique reopened issues with first completions in each week."""
    first_completion: dict[str, IssueEvent] = {}
    for event in sorted(events, key=lambda item: (item.changed_at, item.event_id)):
        if event.field_name.lower() == "status" and event.new_value in done_statuses:
            first_completion.setdefault(event.issue_id, event)

    completions: dict[datetime, int] = defaultdict(int)
    reopened: dict[datetime, set[str]] = defaultdict(set)
    for event in first_completion.values():
        if period.contains(event.changed_at):
            completions[week_start(event.changed_at)] += 1
    for event in events:
        is_reopen = (
            event.field_name.lower() == "status"
            and event.old_value in done_statuses
            and event.new_value not in done_statuses
        )
        if is_reopen and period.contains(event.changed_at):
            reopened[week_start(event.changed_at)].add(event.issue_key)

    cursor = week_start(period.start)
    last_week = week_start(period.end - timedelta(microseconds=1))
    result: list[WeeklyReopenTrend] = []
    while cursor <= last_week:
        keys = tuple(sorted(reopened[cursor]))
        completed = completions[cursor]
        result.append(
            WeeklyReopenTrend(
                week_start=cursor,
                reopened_count=len(keys),
                completed_count=completed,
                reopen_rate_percent=100 * len(keys) / completed if completed else None,
                issue_keys=keys,
            )
        )
        cursor += timedelta(days=7)
    return result
