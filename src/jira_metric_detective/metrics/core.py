from __future__ import annotations

from collections import defaultdict
from datetime import UTC, datetime

from jira_metric_detective.config import WorkflowConfig
from jira_metric_detective.models import Issue, IssueEvent, MetricResult


def _events_by_issue(events: list[IssueEvent]) -> dict[str, list[IssueEvent]]:
    grouped: dict[str, list[IssueEvent]] = defaultdict(list)
    for event in events:
        if event.field_name.lower() == "status":
            grouped[event.issue_id].append(event)
    return {key: sorted(value, key=lambda e: (e.changed_at, e.event_id)) for key, value in grouped.items()}


def _in_period(value: datetime, start: datetime, end: datetime) -> bool:
    return start <= value < end


def _first_cycle(issue: Issue, events: list[IssueEvent], workflow: WorkflowConfig) -> tuple[datetime, datetime] | None:
    active_at: datetime | None = None
    for event in events:
        if event.new_value in workflow.active_statuses and active_at is None:
            active_at = event.changed_at
        if active_at and event.new_value in workflow.done_statuses:
            return active_at, event.changed_at
    return None


def cycle_time(issues: list[Issue], events: list[IssueEvent], start: datetime, end: datetime, workflow: WorkflowConfig) -> tuple[MetricResult, list[dict[str, object]]]:
    records = []
    for issue in issues:
        cycle = _first_cycle(issue, _events_by_issue(events).get(issue.issue_id, []), workflow)
        if cycle and _in_period(cycle[1], start, end):
            records.append({"issue_key": issue.issue_key, "completed_at": cycle[1], "days": (cycle[1] - cycle[0]).total_seconds() / 86400})
    result = MetricResult("cycle_time_days", sum(r["days"] for r in records) / len(records) if records else None, len(records), start, end, "Mean time from first configured active status to first subsequent configured done status; cohort is issues completed in the period.", "Issues without a usable status history are excluded.")
    return result, sorted(records, key=lambda item: float(item["days"]), reverse=True)


def lead_time(issues: list[Issue], events: list[IssueEvent], start: datetime, end: datetime, workflow: WorkflowConfig) -> MetricResult:
    records = []
    by_issue = _events_by_issue(events)
    for issue in issues:
        cycle = _first_cycle(issue, by_issue.get(issue.issue_id, []), workflow)
        if cycle and _in_period(cycle[1], start, end):
            records.append((cycle[1] - issue.created_at).total_seconds() / 86400)
    return MetricResult("lead_time_days", sum(records) / len(records) if records else None, len(records), start, end, "Mean time from issue creation to first configured done status; cohort is issues completed in the period.", "Issues without a usable completion transition are excluded.")


