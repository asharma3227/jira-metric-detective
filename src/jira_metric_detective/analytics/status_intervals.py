"""Reconstruct transparent workflow-status intervals from Jira changelogs."""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime

from jira_metric_detective.models import Issue, IssueEvent, StatusInterval


def reconstruct_status_intervals(
    issues: list[Issue], events: list[IssueEvent], as_of: datetime
) -> list[StatusInterval]:
    """Build known status visits without inventing unknown historical starts.

    The first observed old status is retained only as a partial interval. It is
    useful for timelines, but duration aggregations must exclude it.
    """
    events_by_issue: dict[str, list[IssueEvent]] = defaultdict(list)
    for event in events:
        if event.field_name.lower() == "status" and event.changed_at <= as_of:
            events_by_issue[event.issue_id].append(event)

    intervals: list[StatusInterval] = []
    for issue in issues:
        status_events = sorted(
            events_by_issue.get(issue.issue_id, []), key=lambda event: (event.changed_at, event.event_id)
        )
        if not status_events or issue.created_at > as_of:
            continue

        first = status_events[0]
        if first.old_value and issue.created_at < first.changed_at:
            intervals.append(
                StatusInterval(
                    issue_id=issue.issue_id,
                    issue_key=issue.issue_key,
                    status=first.old_value,
                    entered_at=issue.created_at,
                    exited_at=first.changed_at,
                    is_complete=True,
                    is_partial=True,
                )
            )

        current_status = first.new_value
        entered_at = first.changed_at
        for event in status_events[1:]:
            if not current_status or event.new_value == current_status:
                continue
            intervals.append(
                StatusInterval(
                    issue_id=issue.issue_id,
                    issue_key=issue.issue_key,
                    status=current_status,
                    entered_at=entered_at,
                    exited_at=event.changed_at,
                    is_complete=True,
                )
            )
            current_status = event.new_value
            entered_at = event.changed_at

        if current_status:
            intervals.append(
                StatusInterval(
                    issue_id=issue.issue_id,
                    issue_key=issue.issue_key,
                    status=current_status,
                    entered_at=entered_at,
                    exited_at=as_of,
                    is_complete=False,
                )
            )

    return sorted(intervals, key=lambda interval: (interval.entered_at, interval.issue_key, interval.status))
