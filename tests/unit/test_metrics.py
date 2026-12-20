from datetime import UTC, datetime

from jira_metric_detective.config import WorkflowConfig
from jira_metric_detective.demo import synthetic_dataset
from jira_metric_detective.detector import compare_metrics
from jira_metric_detective.metrics import calculate_all, cycle_time


def moment(day: int) -> datetime:
    return datetime(2026, 1, day, tzinfo=UTC)


def test_cycle_time_uses_configured_transitions_and_returns_evidence() -> None:
    issues, events = synthetic_dataset()
    result, evidence = cycle_time(issues, events, moment(1), moment(28), WorkflowConfig())
    assert result.sample_size == 4
    assert result.value is not None and result.value > 0
    assert evidence[0]["issue_key"] == "DEMO-4"


def test_comparison_creates_observational_finding() -> None:
    issues, events = synthetic_dataset()
    previous, _ = calculate_all(issues, events, moment(1), moment(28), WorkflowConfig())
    current, evidence = calculate_all(issues, events, moment(28), moment(28).replace(month=3), WorkflowConfig())
    findings = compare_metrics(previous, current, 10, evidence)
    cycle = next(item for item in findings if item.metric_name == "cycle_time_days")
    assert "not proof of cause" in cycle.description
    assert cycle.evidence
