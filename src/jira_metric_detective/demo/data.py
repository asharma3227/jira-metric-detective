from __future__ import annotations

from datetime import UTC, datetime, timedelta

from jira_metric_detective.models import Issue, IssueEvent


def _time(day: int) -> datetime:
    return datetime(2026, 1, 1, tzinfo=UTC) + timedelta(days=day)


def synthetic_dataset() -> tuple[list[Issue], list[IssueEvent]]:
    """Safe fictional data: a slower second half and one reopen for investigation."""
    specs = [
        ("DEMO-1", 1, 2, 5, False), ("DEMO-2", 3, 4, 8, False), ("DEMO-3", 7, 8, 12, False),
        ("DEMO-4", 15, 16, 25, False), ("DEMO-5", 18, 19, 32, True), ("DEMO-6", 22, 23, 37, False),
        ("DEMO-7", 28, 29, 45, False), ("DEMO-8", 34, 35, 54, False),
    ]
    issues: list[Issue] = []
    events: list[IssueEvent] = []
    for number, (key, created_day, active_day, done_day, reopen) in enumerate(specs, start=1):
        issue_id = str(1000 + number)
        issues.append(Issue(issue_id, key, "DEMO", "Story", f"Synthetic delivery item {number}", _time(created_day), _time(done_day), "Done"))
        transitions = [(active_day, "To Do", "In Progress"), (active_day + 1, "In Progress", "Code Review"), (done_day, "Code Review", "Done")]
        if reopen:
            transitions += [(done_day + 2, "Done", "In Progress"), (done_day + 7, "In Progress", "Done")]
        for index, (day, old, new) in enumerate(transitions):
            events.append(IssueEvent(f"{issue_id}-{index}", issue_id, key, _time(day), "status", old, new, "synthetic-user"))
    return issues, events
