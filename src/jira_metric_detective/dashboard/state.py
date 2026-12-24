"""Pure selection state helpers used by the Streamlit dashboard."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from jira_metric_detective.analytics import AnalysisPeriod, filter_issues_by_type
from jira_metric_detective.models import Issue, IssueEvent


@dataclass(frozen=True)
class DashboardSelection:
    project_key: str
    issue_types: frozenset[str]
    current_period: AnalysisPeriod
    previous_period: AnalysisPeriod


def event_bounds(events: list[IssueEvent]) -> tuple[datetime, datetime]:
    if not events:
        now = datetime.now(UTC)
        return now - timedelta(days=30), now
    first = min(event.changed_at for event in events)
    last = max(event.changed_at for event in events)
    return first, last + timedelta(days=1)


def previous_period_for(current_period: AnalysisPeriod) -> AnalysisPeriod:
    duration = current_period.end - current_period.start
    return AnalysisPeriod(current_period.start - duration, current_period.start)


def filter_selection(
    issues: list[Issue], events: list[IssueEvent], selected_types: set[str] | None
) -> tuple[list[Issue], list[IssueEvent]]:
    """Keep all available events for selected issues so status history remains usable."""
    filtered_issues = filter_issues_by_type(issues, selected_types)
    selected_ids = {issue.issue_id for issue in filtered_issues}
    return filtered_issues, [event for event in events if event.issue_id in selected_ids]
