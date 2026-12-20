"""Small read-only Jira Cloud REST v3 client.

Only GET/POST search operations are used. The client never writes to Jira.
"""
from __future__ import annotations

import time
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlparse

import httpx


class JiraClientError(RuntimeError):
    """A safe-to-display Jira connection error."""


@dataclass(frozen=True)
class JiraCredentials:
    base_url: str
    email: str
    api_token: str

    def validated_url(self) -> str:
        value = self.base_url.rstrip("/")
        parsed = urlparse(value)
        if parsed.scheme != "https" or not parsed.netloc.endswith(".atlassian.net"):
            raise JiraClientError("Jira base URL must be an https://<site>.atlassian.net URL.")
        return value


class JiraClient:
    def __init__(self, credentials: JiraCredentials, timeout_seconds: float = 30.0) -> None:
        self.base_url = credentials.validated_url()
        self._client = httpx.Client(
            base_url=self.base_url,
            auth=(credentials.email, credentials.api_token),
            headers={"Accept": "application/json"},
            timeout=timeout_seconds,
        )

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> "JiraClient":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def _request(self, method: str, path: str, **kwargs: Any) -> dict[str, Any]:
        for attempt in range(4):
            try:
                response = self._client.request(method, path, **kwargs)
            except httpx.HTTPError as exc:
                raise JiraClientError("Could not reach Jira. Check the site URL and network connection.") from exc
            if response.status_code == 429 and attempt < 3:
                time.sleep(min(float(response.headers.get("Retry-After", "1")), 10.0))
                continue
            if response.status_code in (401, 403):
                raise JiraClientError("Jira rejected the credentials or the account lacks permission.")
            if response.status_code >= 400:
                raise JiraClientError(f"Jira request failed ({response.status_code}).")
            data = response.json()
            if not isinstance(data, dict):
                raise JiraClientError("Jira returned an unexpected response shape.")
            return data
        raise JiraClientError("Jira rate-limited repeated requests; try again shortly.")

    def list_projects(self, page_size: int = 50) -> list[dict[str, Any]]:
        start_at, projects = 0, []
        while True:
            page = self._request("GET", "/rest/api/3/project/search", params={"startAt": start_at, "maxResults": page_size})
            projects.extend(page.get("values", []))
            if page.get("isLast", True):
                return projects
            start_at += len(page.get("values", []))

    def iter_issues(self, project_key: str, page_size: int = 100) -> Iterator[dict[str, Any]]:
        token: str | None = None
        fields = ["summary", "issuetype", "project", "created", "resolutiondate", "status", "sprint"]
        while True:
            body: dict[str, Any] = {
                "jql": f'project = "{project_key}" ORDER BY created ASC',
                "maxResults": page_size,
                "fields": fields,
            }
            if token:
                body["nextPageToken"] = token
            page = self._request("POST", "/rest/api/3/search/jql", json=body)
            yield from page.get("issues", [])
            if page.get("isLast", True):
                return
            token = page.get("nextPageToken")
            if not token:
                raise JiraClientError("Jira indicated more issue pages but supplied no page token.")

    def iter_changelog(self, issue_key: str, page_size: int = 100) -> Iterator[dict[str, Any]]:
        start_at = 0
        while True:
            page = self._request("GET", f"/rest/api/3/issue/{issue_key}/changelog", params={"startAt": start_at, "maxResults": page_size})
            values = page.get("values", [])
            yield from values
            if page.get("isLast", start_at + len(values) >= page.get("total", 0)):
                return
            if not values:
                return
            start_at += len(values)
