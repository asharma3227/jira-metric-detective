"""Data-quality signals shown alongside local delivery analytics."""
from __future__ import annotations

from jira_metric_detective.models import DataQualityResult, Issue, IssueEvent, StatusInterval


def profile_data_quality(
    issues: list[Issue], events: list[IssueEvent], intervals: list[StatusInterval], cycle_sample_size: int
) -> list[DataQualityResult]:
    status_issue_ids = {event.issue_id for event in events if event.field_name.lower() == "status"}
    without_status_history = sum(issue.issue_id not in status_issue_ids for issue in issues)
    partial_intervals = sum(interval.is_partial for interval in intervals)
    open_intervals = sum(not interval.is_complete for interval in intervals)
    return [
        DataQualityResult(
            check_name="Status history coverage",
            status="good" if not without_status_history else "warning",
            affected_records=without_status_history,
            total_records=len(issues),
            message=(
                "Every selected issue has at least one status-history event."
                if not without_status_history
                else f"{without_status_history} selected issue(s) have no status-history event."
            ),
            recommendation="Use a date range with retained issue changelogs before interpreting duration metrics."
            if without_status_history
            else None,
        ),
        DataQualityResult(
            check_name="Interval completeness",
            status="good" if not partial_intervals and not open_intervals else "warning",
            affected_records=partial_intervals + open_intervals,
            total_records=len(intervals),
            message=(
                "All reconstructed intervals are closed and have known starts."
                if not partial_intervals and not open_intervals
                else f"{partial_intervals} partial and {open_intervals} open status interval(s) are excluded from duration aggregates."
            ),
            recommendation="Use the issue timeline to inspect partial or currently open work."
            if partial_intervals or open_intervals
            else None,
        ),
        DataQualityResult(
            check_name="Cycle-time sample",
            status="good" if cycle_sample_size >= 5 else "warning",
            affected_records=cycle_sample_size,
            total_records=len(issues),
            message=(
                f"Cycle-time distribution uses {cycle_sample_size} completed issue(s)."
                if cycle_sample_size >= 5
                else f"Cycle-time distribution uses only {cycle_sample_size} completed issue(s); treat percentiles as directional."
            ),
            recommendation="Widen the period or wait for more completed work before comparing distributions."
            if cycle_sample_size < 5
            else None,
        ),
        DataQualityResult(
            check_name="Unavailable history",
            status="unavailable",
            affected_records=0,
            total_records=len(issues),
            message="Historical sprint membership, estimate changes, priority, and assignee history are not calculated in this local Phase 2 view.",
            recommendation="Do not infer sprint or estimate metrics from the current issue fields alone.",
        ),
    ]
