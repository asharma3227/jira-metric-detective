"""Work-in-progress aging based on the latest known active status."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from jira_metric_detective.analytics.status_intervals import reconstruct_status_intervals
from jira_metric_detective.models import Issue, IssueEvent


@dataclass(frozen=True)
class AgingWipItem:
    issue_key: str
    status: str
    entered_at: datetime
    age_days: float


def aging_wip(
    issues: list[Issue], events: list[IssueEvent], snapshot: datetime, active_statuses: frozenset[str]
) -> list[AgingWipItem]:
    """Return open active-status visits, oldest first.

    An item is included only when its entry into the current active status is
    visible in the changelog. Unknown starting states are not estimated.
    """
    items = [
        AgingWipItem(
            issue_key=interval.issue_key,
            status=interval.status,
            entered_at=interval.entered_at,
            age_days=(snapshot - interval.entered_at).total_seconds() / 86_400,
        )
        for interval in reconstruct_status_intervals(issues, events, snapshot)
        if not interval.is_complete and not interval.is_partial and interval.status in active_statuses
    ]
    return sorted(items, key=lambda item: (-item.age_days, item.issue_key))
