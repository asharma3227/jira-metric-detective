from datetime import UTC, datetime

from jira_metric_detective.analytics import profile_data_quality, reconstruct_status_intervals
from jira_metric_detective.demo import synthetic_dataset


def test_reports_missing_history_small_sample_and_unavailable_dimensions() -> None:
    issues, events = synthetic_dataset()
    results = {item.check_name: item for item in profile_data_quality(issues, [], [], 2)}
    assert results["Status history coverage"].status == "warning"
    assert results["Status history coverage"].affected_records == len(issues)
    assert results["Cycle-time sample"].status == "warning"
    assert results["Unavailable history"].status == "unavailable"


def test_reports_open_and_partial_intervals_without_hiding_them() -> None:
    issues, events = synthetic_dataset()
    intervals = reconstruct_status_intervals(issues, events, datetime(2026, 2, 1, tzinfo=UTC))
    result = {item.check_name: item for item in profile_data_quality(issues, events, intervals, 8)}
    assert result["Status history coverage"].status == "good"
    assert result["Interval completeness"].status == "warning"
