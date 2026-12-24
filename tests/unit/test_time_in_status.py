from datetime import UTC, datetime

import pytest

from jira_metric_detective.analytics import time_in_status
from jira_metric_detective.models import StatusInterval


def moment(day: int) -> datetime:
    return datetime(2026, 1, day, tzinfo=UTC)


def test_summarizes_complete_non_partial_status_visits() -> None:
    intervals = [
        StatusInterval("1", "DEMO-1", "In Progress", moment(1), moment(3), True),
        StatusInterval("2", "DEMO-2", "In Progress", moment(1), moment(5), True),
        StatusInterval("3", "DEMO-3", "Code Review", moment(2), moment(3), True),
        StatusInterval("4", "DEMO-4", "To Do", moment(1), moment(4), True, is_partial=True),
        StatusInterval("5", "DEMO-5", "In Progress", moment(2), moment(5), False),
    ]

    summary = {row.status: row for row in time_in_status(intervals)}
    assert summary["In Progress"].visits == 2
    assert summary["In Progress"].mean_days == 3
    assert summary["In Progress"].p85_days == pytest.approx(3.7)
    assert summary["Code Review"].total_days == 1
    assert "To Do" not in summary
