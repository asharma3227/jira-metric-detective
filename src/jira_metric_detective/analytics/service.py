"""One local analytics snapshot for the dashboard's selected cohort and period."""
from __future__ import annotations

from dataclasses import dataclass

from jira_metric_detective.analytics.aging import AgingWipItem, aging_wip
from jira_metric_detective.analytics.distribution import IssueTypeDistribution, issue_type_distribution
from jira_metric_detective.analytics.flow import FlowEfficiencyItem, average_flow_efficiency, flow_efficiency
from jira_metric_detective.analytics.periods import AnalysisPeriod
from jira_metric_detective.analytics.reopens import WeeklyReopenTrend, weekly_reopen_trend
from jira_metric_detective.analytics.statistics import DistributionSummary, summarize_distribution
from jira_metric_detective.analytics.status_intervals import reconstruct_status_intervals
from jira_metric_detective.analytics.throughput import WeeklyThroughput, weekly_throughput
from jira_metric_detective.analytics.time_in_status import StatusDurationSummary, time_in_status
from jira_metric_detective.config import WorkflowConfig
from jira_metric_detective.metrics import calculate_all
from jira_metric_detective.models import Issue, IssueEvent, MetricResult


@dataclass(frozen=True)
class AnalyticsSnapshot:
    period: AnalysisPeriod
    metrics: tuple[MetricResult, ...]
    cycle_time_distribution: DistributionSummary
    throughput: tuple[WeeklyThroughput, ...]
    aging_wip: tuple[AgingWipItem, ...]
    status_durations: tuple[StatusDurationSummary, ...]
    flow_items: tuple[FlowEfficiencyItem, ...]
    average_flow_efficiency: float | None
    reopen_trend: tuple[WeeklyReopenTrend, ...]
    issue_type_mix: tuple[IssueTypeDistribution, ...]
    cycle_time_evidence: tuple[dict[str, object], ...]


def build_analytics_snapshot(
    issues: list[Issue], events: list[IssueEvent], period: AnalysisPeriod, workflow: WorkflowConfig
) -> AnalyticsSnapshot:
    metrics, evidence = calculate_all(issues, events, period.start, period.end, workflow)
    cycle_evidence = tuple(evidence.get("cycle_time_days", []))
    cycle_values = [float(item["days"]) for item in cycle_evidence]
    intervals = reconstruct_status_intervals(issues, events, period.end)
    flow_items = flow_efficiency(intervals, workflow.active_statuses, workflow.done_statuses)
    return AnalyticsSnapshot(
        period=period,
        metrics=tuple(metrics),
        cycle_time_distribution=summarize_distribution(cycle_values),
        throughput=tuple(weekly_throughput(issues, events, period, workflow.done_statuses)),
        aging_wip=tuple(aging_wip(issues, events, period.end, workflow.active_statuses)),
        status_durations=tuple(time_in_status(intervals, period)),
        flow_items=tuple(flow_items),
        average_flow_efficiency=average_flow_efficiency(flow_items),
        reopen_trend=tuple(weekly_reopen_trend(events, period, workflow.done_statuses)),
        issue_type_mix=tuple(issue_type_distribution(issues)),
        cycle_time_evidence=cycle_evidence,
    )
