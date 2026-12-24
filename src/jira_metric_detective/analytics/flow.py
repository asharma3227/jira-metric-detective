"""Flow-efficiency analysis from known workflow-status intervals."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from jira_metric_detective.models import StatusInterval


@dataclass(frozen=True)
class FlowEfficiencyItem:
    issue_key: str
    active_days: float
    observed_days: float
    efficiency_percent: float
    is_partial: bool


def flow_efficiency(
    intervals: list[StatusInterval], active_statuses: frozenset[str], done_statuses: frozenset[str]
) -> list[FlowEfficiencyItem]:
    """Calculate active time as a share of known pre-completion workflow time.

    An issue is excluded if it has no observed completion transition. When
    earlier status history is partial, the observed ratio is retained and
    labelled as partial rather than represented as a full-life-cycle result.
    """
    by_issue: dict[str, list[StatusInterval]] = defaultdict(list)
    for interval in intervals:
        by_issue[interval.issue_id].append(interval)

    results: list[FlowEfficiencyItem] = []
    for issue_intervals in by_issue.values():
        ordered = sorted(issue_intervals, key=lambda item: item.entered_at)
        done_index = next((index for index, item in enumerate(ordered) if item.status in done_statuses), None)
        if done_index is None:
            continue
        observed = [
            item
            for item in ordered[:done_index]
            if item.is_complete and not item.is_partial and item.duration_days is not None
        ]
        if not observed:
            continue
        observed_days = sum(item.duration_days or 0 for item in observed)
        active_days = sum(item.duration_days or 0 for item in observed if item.status in active_statuses)
        if observed_days:
            results.append(
                FlowEfficiencyItem(
                    issue_key=ordered[0].issue_key,
                    active_days=active_days,
                    observed_days=observed_days,
                    efficiency_percent=100 * active_days / observed_days,
                    is_partial=any(item.is_partial for item in ordered[:done_index]),
                )
            )
    return sorted(results, key=lambda item: (item.efficiency_percent, item.issue_key))


def average_flow_efficiency(items: list[FlowEfficiencyItem]) -> float | None:
    return sum(item.efficiency_percent for item in items) / len(items) if items else None
