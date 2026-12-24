"""Completed-work throughput grouped into calendar weeks."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, time, timedelta

from jira_metric_detective.analytics.periods import AnalysisPeriod
from jira_metric_detective.models import Issue, IssueEvent


@dataclass(frozen=True)
class WeeklyThroughput:
    week_start: datetime
    completed_count: int
    issue_keys: tuple[str, ...]


def _week_start(moment: datetime) -> datetime:
    monday = moment.date() - timedelta(days=moment.weekday())
    return datetime.combine(monday, time.min, tzinfo=moment.tzinfo)


def weekly_throughput(
    issues: list[Issue], events: list[IssueEvent], period: AnalysisPeriod, done_statuses: frozenset[str]
) -> list[WeeklyThroughput]:
    """Count an issue once, in the week it first reaches a configured done status."""
    issue_keys = {issue.issue_id: issue.issue_key for issue in issues}
    first_completion: dict[str, IssueEvent] = {}
    for event in sorted(events, key=lambda item: (item.changed_at, item.event_id)):
        if event.field_name.lower() == "status" and event.new_value in done_statuses:
            first_completion.setdefault(event.issue_id, event)

    weeks: dict[datetime, list[str]] = defaultdict(list)
    cursor = _week_start(period.start)
    last_week = _week_start(period.end - timedelta(microseconds=1))
    while cursor <= last_week:
        weeks[cursor] = []
        cursor += timedelta(days=7)
    for issue_id, event in first_completion.items():
        if period.contains(event.changed_at):
            weeks[_week_start(event.changed_at)].append(issue_keys.get(issue_id, event.issue_key))
    return [
        WeeklyThroughput(week_start=week, completed_count=len(keys), issue_keys=tuple(sorted(keys)))
        for week, keys in sorted(weeks.items())
    ]
