import httpx

from jira_metric_detective.connectors import JiraClient, JiraCredentials


def test_client_paginates_projects_issues_and_changelogs() -> None:
    calls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(str(request.url))
        if request.url.path.endswith("/project/search"):
            return httpx.Response(200, json={"isLast": True, "values": [{"key": "DEMO"}]})
        if request.url.path.endswith("/search/jql"):
            assert request.method == "POST"
            return httpx.Response(200, json={"isLast": True, "issues": [{"key": "DEMO-1"}]})
        if request.url.path.endswith("/DEMO-1/changelog"):
            return httpx.Response(200, json={"isLast": True, "values": [{"id": "1"}]})
        return httpx.Response(404)

    client = JiraClient(JiraCredentials("https://demo.atlassian.net", "me@example.com", "token"))
    client._client = httpx.Client(base_url="https://demo.atlassian.net", transport=httpx.MockTransport(handler))
    try:
        assert client.list_projects() == [{"key": "DEMO"}]
        assert list(client.iter_issues("DEMO")) == [{"key": "DEMO-1"}]
        assert list(client.iter_changelog("DEMO-1")) == [{"id": "1"}]
    finally:
        client.close()
    assert len(calls) == 3
