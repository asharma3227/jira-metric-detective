from datetime import UTC, datetime

from jira_metric_detective.analytics import AnalysisPeriod, weekly_throughput
from jira_metric_detective.models import Issue, IssueEvent


def moment(day: int) -> datetime:
    return datetime(2026, 1, day, tzinfo=UTC)


def issue(identifier: str) -> Issue:
    return Issue(identifier, f"DEMO-{identifier}", "DEMO", "Story", None, moment(1), None, "Done")


def event(identifier: str, event_id: str, day: int) -> IssueEvent:
    return IssueEvent(event_id, identifier, f"DEMO-{identifier}", moment(day), "status", "In Progress", "Done")


def test_counts_first_completion_per_issue_by_week() -> None:
    issues = [issue("1"), issue("2")]
    events = [event("1", "a", 7), event("1", "b", 14), event("2", "c", 14)]
    result = weekly_throughput(issues, events, AnalysisPeriod(moment(5), moment(19)), frozenset({"Done"}))

    assert [item.completed_count for item in result] == [1, 1]
    assert result[0].issue_keys == ("DEMO-1",)
    assert result[1].issue_keys == ("DEMO-2",)
