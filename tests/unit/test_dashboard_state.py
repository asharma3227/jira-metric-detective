from datetime import UTC, datetime

from jira_metric_detective.analytics import AnalysisPeriod
from jira_metric_detective.demo import analytics_demo_dataset
from jira_metric_detective.dashboard.state import event_bounds, filter_selection, previous_period_for


def test_creates_equal_length_previous_period() -> None:
    current = AnalysisPeriod(datetime(2026, 2, 1, tzinfo=UTC), datetime(2026, 2, 15, tzinfo=UTC))
    previous = previous_period_for(current)
    assert previous.start == datetime(2026, 1, 18, tzinfo=UTC)
    assert previous.end == current.start


def test_filters_issues_without_discarding_their_earlier_history() -> None:
    issues, events = analytics_demo_dataset()
    filtered_issues, filtered_events = filter_selection(issues, events, {"Bug"})
    selected_ids = {issue.issue_id for issue in filtered_issues}
    assert filtered_issues
    assert all(issue.issue_type == "Bug" for issue in filtered_issues)
    assert all(event.issue_id in selected_ids for event in filtered_events)
    lower, upper = event_bounds(filtered_events)
    assert lower < upper
