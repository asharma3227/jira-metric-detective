from datetime import UTC, datetime

from jira_metric_detective.analytics import issue_type_distribution
from jira_metric_detective.models import Issue


def issue(identifier: str, issue_type: str | None) -> Issue:
    return Issue(
        identifier,
        f"DEMO-{identifier}",
        "DEMO",
        issue_type,
        None,
        datetime(2026, 1, 1, tzinfo=UTC),
        None,
        "To Do",
    )


def test_summarizes_issue_type_mix_with_missing_values() -> None:
    result = issue_type_distribution([issue("1", "Story"), issue("2", "Bug"), issue("3", "Story"), issue("4", None)])
    assert [(row.issue_type, row.count, row.percent) for row in result] == [
        ("Story", 2, 50.0),
        ("Bug", 1, 25.0),
        ("Unspecified", 1, 25.0),
    ]


def test_returns_no_distribution_for_empty_cohort() -> None:
    assert issue_type_distribution([]) == []
