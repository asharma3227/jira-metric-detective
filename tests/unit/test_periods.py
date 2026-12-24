from datetime import UTC, datetime

import pytest

from jira_metric_detective.analytics import AnalysisPeriod, filter_events, filter_issues_active_in_period, filter_issues_by_type
from jira_metric_detective.demo import synthetic_dataset


def at(day: int) -> datetime:
    return datetime(2026, 1, day, tzinfo=UTC)


def test_period_is_start_inclusive_and_end_exclusive() -> None:
    period = AnalysisPeriod(at(2), at(5))
    assert period.contains(at(2))
    assert not period.contains(at(5))
    with pytest.raises(ValueError):
        AnalysisPeriod(at(5), at(5))


def test_filters_issues_events_and_issue_types() -> None:
    issues, events = synthetic_dataset()
    period = AnalysisPeriod(at(1), at(10))
    active = filter_issues_active_in_period(issues, period)
    assert {issue.issue_key for issue in active} == {"DEMO-1", "DEMO-2", "DEMO-3"}
    assert all(period.contains(event.changed_at) for event in filter_events(events, period))
    assert len(filter_issues_by_type(issues, {"Story"})) == len(issues)
    assert filter_issues_by_type(issues, {"Bug"}) == []
