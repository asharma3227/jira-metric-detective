from datetime import UTC, datetime

from jira_metric_detective.analytics import reconstruct_status_intervals
from jira_metric_detective.demo import synthetic_dataset


def at(day: int) -> datetime:
    return datetime(2026, 1, day, tzinfo=UTC)


def test_reconstructs_known_complete_and_open_status_intervals() -> None:
    issues, events = synthetic_dataset()
    intervals = [interval for interval in reconstruct_status_intervals(issues, events, at(7)) if interval.issue_key == "DEMO-1"]

    assert [(interval.status, interval.is_complete, interval.is_partial) for interval in intervals] == [
        ("To Do", True, True),
        ("In Progress", True, False),
        ("Code Review", True, False),
        ("Done", False, False),
    ]
    assert intervals[1].duration_days == 1
    assert intervals[-1].duration_days == 1


def test_ignores_status_changes_after_snapshot() -> None:
    issues, events = synthetic_dataset()
    intervals = reconstruct_status_intervals(issues, events, at(3))
    demo_one = [interval for interval in intervals if interval.issue_key == "DEMO-1"]
    assert demo_one[-1].status == "In Progress"
    assert not demo_one[-1].is_complete
