"""Work-item mix summaries for filtered local issue cohorts."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from jira_metric_detective.models import Issue


@dataclass(frozen=True)
class IssueTypeDistribution:
    issue_type: str
    count: int
    percent: float


def issue_type_distribution(issues: list[Issue]) -> list[IssueTypeDistribution]:
    """Show the mix of issue types, retaining missing values transparently."""
    total = len(issues)
    if not total:
        return []
    counts = Counter(issue.issue_type or "Unspecified" for issue in issues)
    return [
        IssueTypeDistribution(issue_type=issue_type, count=count, percent=100 * count / total)
        for issue_type, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    ]
