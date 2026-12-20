from __future__ import annotations

from pathlib import Path

import duckdb

from jira_metric_detective.models import Issue, IssueEvent


class DuckDBStore:
    """Local analytical store. Upserts make a repeated sync idempotent."""

    def __init__(self, path: str | Path = ":memory:") -> None:
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.connection = duckdb.connect(self.path)
        self._create_schema()

    def close(self) -> None:
        self.connection.close()

    def _create_schema(self) -> None:
        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS issues (
                issue_id VARCHAR PRIMARY KEY, issue_key VARCHAR, project_key VARCHAR,
                issue_type VARCHAR, summary VARCHAR, created_at TIMESTAMPTZ,
                resolved_at TIMESTAMPTZ, current_status VARCHAR, sprint_json VARCHAR
            );
            CREATE TABLE IF NOT EXISTS issue_events (
                event_id VARCHAR PRIMARY KEY, issue_id VARCHAR, issue_key VARCHAR,
                changed_at TIMESTAMPTZ, field_name VARCHAR, old_value VARCHAR,
                new_value VARCHAR, author_id VARCHAR
            );
        """)

    def upsert(self, issues: list[Issue], events: list[IssueEvent]) -> None:
        if issues:
            self.connection.executemany(
                "INSERT OR REPLACE INTO issues VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                [(i.issue_id, i.issue_key, i.project_key, i.issue_type, i.summary, i.created_at, i.resolved_at, i.current_status, i.sprint_json) for i in issues],
            )
        if events:
            self.connection.executemany(
                "INSERT OR REPLACE INTO issue_events VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                [(e.event_id, e.issue_id, e.issue_key, e.changed_at, e.field_name, e.old_value, e.new_value, e.author_id) for e in events],
            )

    def issues(self, project_key: str | None = None) -> list[Issue]:
        query = "SELECT * FROM issues"
        params: list[str] = []
        if project_key:
            query += " WHERE project_key = ?"
            params.append(project_key)
        result = self.connection.execute(query + " ORDER BY created_at", params)
        columns = [column[0] for column in result.description]
        return [Issue(**dict(zip(columns, row))) for row in result.fetchall()]

    def events(self, project_key: str | None = None) -> list[IssueEvent]:
        query = "SELECT e.* FROM issue_events e"
        params: list[str] = []
        if project_key:
            query += " JOIN issues i ON i.issue_id = e.issue_id WHERE i.project_key = ?"
            params.append(project_key)
        result = self.connection.execute(query + " ORDER BY changed_at, event_id", params)
        columns = [column[0] for column in result.description]
        return [IssueEvent(**dict(zip(columns, row))) for row in result.fetchall()]

    def project_keys(self) -> list[str]:
        return [row[0] for row in self.connection.execute("SELECT DISTINCT project_key FROM issues ORDER BY project_key").fetchall()]

