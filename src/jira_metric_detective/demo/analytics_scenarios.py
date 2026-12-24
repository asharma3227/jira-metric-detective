"""Additional fictional scenarios that make the Phase 2 analytics explorable."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta

from jira_metric_detective.demo.data import synthetic_dataset
from jira_metric_detective.models import Issue, IssueEvent


def _time(day: int) -> datetime:
    return datetime(2026, 1, 1, tzinfo=UTC) + timedelta(days=day)


def analytics_demo_dataset() -> tuple[list[Issue], list[IssueEvent]]:
    """Return safe, fictional delivery patterns with bottlenecks and aging WIP."""
    issues, events = synthetic_dataset()
    scenarios = [
        ("DEMO-9", "Bug", 8, [(9, "To Do", "In Progress"), (10, "In Progress", "Code Review"), (17, "Code Review", "Done")]),
        ("DEMO-10", "Task", 12, [(14, "To Do", "In Progress"), (16, "In Progress", "In Testing"), (18, "In Testing", "Done")]),
        ("DEMO-11", "Story", 20, [(21, "To Do", "In Progress"), (24, "In Progress", "Code Review"), (36, "Code Review", "Done")]),
        ("DEMO-12", "Bug", 24, [(25, "To Do", "In Progress"), (27, "In Progress", "Code Review"), (30, "Code Review", "In Progress"), (34, "In Progress", "Done")]),
        ("DEMO-13", "Task", 30, [(31, "To Do", "In Progress"), (37, "In Progress", "Code Review"), (43, "Code Review", "Done")]),
        ("DEMO-14", "Story", 38, [(39, "To Do", "In Progress")]),
        ("DEMO-15", "Bug", 41, [(42, "To Do", "In Progress"), (43, "In Progress", "Code Review")]),
        ("DEMO-16", "Task", 45, [(46, "To Do", "In Progress"), (49, "In Progress", "In Testing")]),
    ]
    for number, (key, issue_type, created_day, transitions) in enumerate(scenarios, start=9):
        issue_id = str(1000 + number)
        resolved_at = _time(transitions[-1][0]) if transitions[-1][2] == "Done" else None
        current_status = transitions[-1][2]
        issues.append(
            Issue(
                issue_id=issue_id,
                issue_key=key,
                project_key="DEMO",
                issue_type=issue_type,
                summary=f"Synthetic Phase 2 scenario {number}",
                created_at=_time(created_day),
                resolved_at=resolved_at,
                current_status=current_status,
            )
        )
        for index, (day, old, new) in enumerate(transitions):
            events.append(
                IssueEvent(
                    event_id=f"{issue_id}-phase2-{index}",
                    issue_id=issue_id,
                    issue_key=key,
                    changed_at=_time(day),
                    field_name="status",
                    old_value=old,
                    new_value=new,
                    author_id="synthetic-user",
                )
            )
    return issues, events
