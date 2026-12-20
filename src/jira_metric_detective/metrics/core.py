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


def reopen_rate(issues: list[Issue], events: list[IssueEvent], start: datetime, end: datetime, workflow: WorkflowConfig) -> MetricResult:
    by_issue = _events_by_issue(events)
    completed, reopened = 0, 0
    for issue in issues:
        history = by_issue.get(issue.issue_id, [])
        had_done = False
        completed_in_period = False
        was_reopened = False
        for event in history:
            if event.new_value in workflow.done_statuses:
                had_done = True
                completed_in_period |= _in_period(event.changed_at, start, end)
            elif had_done and event.new_value not in workflow.done_statuses:
                was_reopened = True
        if completed_in_period:
            completed += 1
            reopened += int(was_reopened)
    return MetricResult("reopen_rate_percent", 100 * reopened / completed if completed else None, completed, start, end, "Percentage of issues completed in the period that later transitioned from a configured done status to another status.", "Reopens before the selected completion period are excluded.")


def review_duration(issues: list[Issue], events: list[IssueEvent], start: datetime, end: datetime, workflow: WorkflowConfig) -> MetricResult:
    by_issue = _events_by_issue(events)
    durations: list[float] = []
    for issue in issues:
        entered: datetime | None = None
        for event in by_issue.get(issue.issue_id, []):
            if event.new_value in workflow.review_statuses and entered is None:
                entered = event.changed_at
            elif entered and event.new_value not in workflow.review_statuses:
                if _in_period(event.changed_at, start, end):
                    durations.append((event.changed_at - entered).total_seconds() / 86400)
                entered = None
    return MetricResult("review_duration_days", sum(durations) / len(durations) if durations else None, len(durations), start, end, "Mean duration of completed visits to configured review statuses ending in the period.", "Open review visits are not included because their end time is unknown.")


def wip(issues: list[Issue], events: list[IssueEvent], snapshot: datetime, workflow: WorkflowConfig) -> MetricResult:
    by_issue = _events_by_issue(events)
    count = 0
    for issue in issues:
        state: str | None = None
        for event in by_issue.get(issue.issue_id, []):
            if event.changed_at > snapshot:
                break
            state = event.new_value
        if state in workflow.active_statuses:
            count += 1
    return MetricResult("wip_count", float(count), count, snapshot, snapshot, "Count of issues whose latest known status at the period end is a configured active status.", "Issues with no status-history entry before the snapshot are excluded.")


def calculate_all(issues: list[Issue], events: list[IssueEvent], start: datetime, end: datetime, workflow: WorkflowConfig) -> tuple[list[MetricResult], dict[str, list[dict[str, object]]]]:
    cycle, cycle_evidence = cycle_time(issues, events, start, end, workflow)
    results = [cycle, lead_time(issues, events, start, end, workflow), reopen_rate(issues, events, start, end, workflow), review_duration(issues, events, start, end, workflow), wip(issues, events, end, workflow)]
    return results, {"cycle_time_days": cycle_evidence}
