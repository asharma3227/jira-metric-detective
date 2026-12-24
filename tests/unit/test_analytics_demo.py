from jira_metric_detective.demo import analytics_demo_dataset


def test_phase_two_demo_includes_multiple_types_bottlenecks_and_open_work() -> None:
    issues, events = analytics_demo_dataset()
    issue_by_key = {issue.issue_key: issue for issue in issues}
    assert len(issues) == 16
    assert {issue.issue_type for issue in issues} == {"Story", "Bug", "Task"}
    assert issue_by_key["DEMO-14"].resolved_at is None
    assert issue_by_key["DEMO-15"].current_status == "Code Review"
    assert len(events) > 26
