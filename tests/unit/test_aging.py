from datetime import UTC, datetime

from jira_metric_detective.analytics import aging_wip
from jira_metric_detective.models import Issue, IssueEvent


def moment(day: int) -> datetime:
    return datetime(2026, 1, day, tzinfo=UTC)


def test_returns_open_active_statuses_oldest_first() -> None:
    issues = [
        Issue("1", "DEMO-1", "DEMO", "Story", None, moment(1), None, "In Progress"),
        Issue("2", "DEMO-2", "DEMO", "Story", None, moment(1), None, "Done"),
    ]
    events = [
        IssueEvent("a", "1", "DEMO-1", moment(2), "status", "To Do", "In Progress"),
        IssueEvent("b", "2", "DEMO-2", moment(3), "status", "To Do", "In Progress"),
        IssueEvent("c", "2", "DEMO-2", moment(5), "status", "In Progress", "Done"),
    ]

    result = aging_wip(issues, events, moment(7), frozenset({"In Progress"}))
    assert [(item.issue_key, item.status, item.age_days) for item in result] == [("DEMO-1", "In Progress", 5.0)]
