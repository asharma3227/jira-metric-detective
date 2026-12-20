from __future__ import annotations

from dataclasses import dataclass

from jira_metric_detective.connectors import JiraClient
from jira_metric_detective.models import Issue, IssueEvent
from jira_metric_detective.transformations import normalize_changelog, normalize_issue


@dataclass(frozen=True)
class ExtractionResult:
    issues: list[Issue]
    events: list[IssueEvent]
    failures: list[str]


def extract_project(client: JiraClient, project_key: str) -> ExtractionResult:
    """Read issues and their changelogs. A single inaccessible issue is reported, not fatal."""
    issues: list[Issue] = []
    events: list[IssueEvent] = []
    failures: list[str] = []
    for raw_issue in client.iter_issues(project_key):
        try:
            issue = normalize_issue(raw_issue)
            history = list(client.iter_changelog(issue.issue_key))
            issues.append(issue)
            events.extend(normalize_changelog(issue, history))
        except (KeyError, ValueError, RuntimeError) as exc:
            failures.append(f"{raw_issue.get('key', '<unknown>')}: {exc}")
    return ExtractionResult(issues, events, failures)
