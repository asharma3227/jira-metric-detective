from datetime import UTC, datetime

from jira_metric_detective.analytics import AnalysisPeriod, weekly_reopen_trend
from jira_metric_detective.models import IssueEvent


def moment(day: int) -> datetime:
    return datetime(2026, 1, day, tzinfo=UTC)


def status_event(issue_id: str, event_id: str, day: int, old: str, new: str) -> IssueEvent:
    return IssueEvent(event_id, issue_id, f"DEMO-{issue_id}", moment(day), "status", old, new)


def test_groups_unique_reopened_issues_with_first_completions_by_week() -> None:
    events = [
        status_event("1", "a", 7, "In Progress", "Done"),
        status_event("1", "b", 8, "Done", "In Progress"),
        status_event("1", "c", 14, "In Progress", "Done"),
        status_event("2", "d", 14, "In Progress", "Done"),
        status_event("2", "e", 15, "Done", "In Progress"),
        status_event("2", "f", 16, "Done", "In Progress"),
    ]
    result = weekly_reopen_trend(events, AnalysisPeriod(moment(5), moment(19)), frozenset({"Done"}))

    assert [(row.completed_count, row.reopened_count) for row in result] == [(1, 1), (1, 1)]
    assert result[0].issue_keys == ("DEMO-1",)
    assert result[1].reopen_rate_percent == 100
