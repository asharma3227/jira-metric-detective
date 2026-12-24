from datetime import UTC, datetime

from jira_metric_detective.analytics import AnalysisPeriod, build_analytics_snapshot
from jira_metric_detective.config import WorkflowConfig
from jira_metric_detective.demo import synthetic_dataset


def moment(month: int, day: int) -> datetime:
    return datetime(2026, month, day, tzinfo=UTC)


def test_builds_one_coherent_snapshot_for_dashboard_consumers() -> None:
    issues, events = synthetic_dataset()
    snapshot = build_analytics_snapshot(issues, events, AnalysisPeriod(moment(1, 1), moment(3, 1)), WorkflowConfig())

    assert {metric.metric_name for metric in snapshot.metrics} == {
        "cycle_time_days",
        "lead_time_days",
        "reopen_rate_percent",
        "review_duration_days",
        "wip_count",
    }
    assert snapshot.cycle_time_distribution.count > 0
    assert snapshot.throughput
    assert snapshot.issue_type_mix[0].issue_type == "Story"
    assert snapshot.cycle_time_evidence
