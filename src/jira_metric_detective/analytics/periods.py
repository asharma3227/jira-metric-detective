"""Reusable local filtering helpers for analytics cohorts."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from jira_metric_detective.models import Issue, IssueEvent


@dataclass(frozen=True)
class AnalysisPeriod:
    start: datetime
    end: datetime

    def __post_init__(self) -> None:
        if self.start.tzinfo is None or self.end.tzinfo is None:
            raise ValueError("Analysis periods must be timezone-aware.")
        if self.start >= self.end:
            raise ValueError("Analysis period end must be after its start.")

    def contains(self, moment: datetime) -> bool:
        return self.start <= moment < self.end


def filter_events(events: list[IssueEvent], period: AnalysisPeriod) -> list[IssueEvent]:
    return [event for event in events if period.contains(event.changed_at)]


def filter_issues_active_in_period(issues: list[Issue], period: AnalysisPeriod) -> list[Issue]:
    """Keep issues that existed at any time in a selected period."""
    return [
        issue
        for issue in issues
        if issue.created_at < period.end and (issue.resolved_at is None or issue.resolved_at >= period.start)
    ]


def filter_issues_by_type(issues: list[Issue], selected_types: set[str] | None) -> list[Issue]:
    if not selected_types:
        return issues
    return [issue for issue in issues if issue.issue_type in selected_types]
