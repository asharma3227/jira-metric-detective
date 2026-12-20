from datetime import UTC, datetime

import pytest

from jira_metric_detective.transformations import normalize_changelog, normalize_issue, parse_jira_time


def test_normalizes_issue_and_orders_status_events() -> None:
    raw = {"id": "1", "key": "DEMO-1", "fields": {"project": {"key": "DEMO"}, "issuetype": {"name": "Story"}, "summary": "Test", "created": "2026-01-01T10:00:00.000+0530", "resolutiondate": None, "status": {"name": "Done"}}}
    issue = normalize_issue(raw)
    histories = [
        {"id": "later", "created": "2026-01-03T00:00:00Z", "items": [{"field": "status", "fromString": "In Progress", "toString": "Done"}]},
        {"id": "earlier", "created": "2026-01-02T00:00:00Z", "items": [{"field": "status", "fromString": "To Do", "toString": "In Progress"}]},
    ]
    events = normalize_changelog(issue, histories)
    assert issue.created_at == datetime(2026, 1, 1, 4, 30, tzinfo=UTC)
    assert [event.new_value for event in events] == ["In Progress", "Done"]


def test_rejects_invalid_timestamp() -> None:
    with pytest.raises(ValueError):
        parse_jira_time("not-a-timestamp")
