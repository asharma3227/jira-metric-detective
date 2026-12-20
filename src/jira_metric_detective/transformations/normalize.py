from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import Any

from jira_metric_detective.models import Issue, IssueEvent


def parse_jira_time(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(UTC)
    except ValueError as exc:
        raise ValueError(f"Invalid Jira timestamp: {value!r}") from exc


def normalize_issue(raw: dict[str, Any]) -> Issue:
    fields = raw.get("fields", {})
    project = fields.get("project") or {}
    status = fields.get("status") or {}
    issue_type = fields.get("issuetype") or {}
    created = parse_jira_time(fields.get("created"))
    if created is None:
        raise ValueError(f"Issue {raw.get('key', '<unknown>')} has no creation time")
    return Issue(
        issue_id=str(raw["id"]), issue_key=str(raw["key"]), project_key=str(project.get("key", "UNKNOWN")),
        issue_type=issue_type.get("name"), summary=fields.get("summary"), created_at=created,
        resolved_at=parse_jira_time(fields.get("resolutiondate")), current_status=status.get("name"),
        sprint_json=json.dumps(fields.get("sprint")) if fields.get("sprint") is not None else None,
    )


def normalize_changelog(issue: Issue, histories: list[dict[str, Any]]) -> list[IssueEvent]:
    events: list[IssueEvent] = []
    for history in histories:
        changed_at = parse_jira_time(history.get("created"))
        if changed_at is None:
            continue
        author = history.get("author") or {}
        for index, item in enumerate(history.get("items", [])):
            events.append(IssueEvent(
                event_id=f"{history.get('id', 'unknown')}:{index}", issue_id=issue.issue_id, issue_key=issue.issue_key,
                changed_at=changed_at, field_name=str(item.get("field", "unknown")),
                old_value=item.get("fromString"), new_value=item.get("toString"), author_id=author.get("accountId"),
            ))
    return sorted(events, key=lambda event: (event.changed_at, event.event_id))
