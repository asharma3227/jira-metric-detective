from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any, Literal


@dataclass(frozen=True)
class Issue:
    issue_id: str
    issue_key: str
    project_key: str
    issue_type: str | None
    summary: str | None
    created_at: datetime
    resolved_at: datetime | None
    current_status: str | None
    sprint_json: str | None = None

    def row(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class IssueEvent:
    event_id: str
    issue_id: str
    issue_key: str
    changed_at: datetime
    field_name: str
    old_value: str | None
    new_value: str | None
    author_id: str | None = None

    def row(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class StatusInterval:
    """A reconstructable visit to a workflow status.

    `is_complete` is false when the interval is still open at the selected
    snapshot. `is_partial` is true when earlier status history was unavailable.
    Partial intervals are displayed, but excluded from duration aggregates.
    """

    issue_id: str
    issue_key: str
    status: str
    entered_at: datetime
    exited_at: datetime | None
    is_complete: bool
    is_partial: bool = False

    @property
    def duration_seconds(self) -> float | None:
        if self.exited_at is None:
            return None
        return max(0.0, (self.exited_at - self.entered_at).total_seconds())

    @property
    def duration_days(self) -> float | None:
        duration = self.duration_seconds
        return duration / 86_400 if duration is not None else None


@dataclass(frozen=True)
class MetricResult:
    metric_name: str
    value: float | None
    sample_size: int
    period_start: datetime
    period_end: datetime
    definition: str
    limitations: str | None = None


@dataclass(frozen=True)
class DataQualityResult:
    """A transparent statement about the reliability of a local calculation."""

    check_name: str
    status: Literal["good", "warning", "unavailable"]
    affected_records: int
    total_records: int
    message: str
    recommendation: str | None = None


@dataclass(frozen=True)
class Finding:
    metric_name: str
    severity: str
    previous_value: float
    current_value: float
    percent_change: float | None
    description: str
    evidence: list[dict[str, Any]]
