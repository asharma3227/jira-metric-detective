from datetime import UTC, datetime

from jira_metric_detective.analytics import average_flow_efficiency, flow_efficiency
from jira_metric_detective.models import StatusInterval


def moment(day: int) -> datetime:
    return datetime(2026, 1, day, tzinfo=UTC)


def test_calculates_observed_flow_efficiency_and_flags_partial_history() -> None:
    intervals = [
        StatusInterval("1", "DEMO-1", "To Do", moment(1), moment(2), True, is_partial=True),
        StatusInterval("1", "DEMO-1", "In Progress", moment(2), moment(4), True),
        StatusInterval("1", "DEMO-1", "Code Review", moment(4), moment(6), True),
        StatusInterval("1", "DEMO-1", "Done", moment(6), moment(7), False),
    ]

    result = flow_efficiency(intervals, frozenset({"In Progress"}), frozenset({"Done"}))
    assert len(result) == 1
    assert result[0].active_days == 2
    assert result[0].observed_days == 4
    assert result[0].efficiency_percent == 50
    assert result[0].is_partial
    assert average_flow_efficiency(result) == 50


def test_excludes_work_without_visible_completion() -> None:
    intervals = [StatusInterval("1", "DEMO-1", "In Progress", moment(2), moment(4), False)]
    assert flow_efficiency(intervals, frozenset({"In Progress"}), frozenset({"Done"})) == []
