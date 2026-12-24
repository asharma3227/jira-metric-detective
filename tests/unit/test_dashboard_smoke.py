from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_dashboard_loads_fictional_demo_without_a_jira_connection(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("JMD_DATABASE_PATH", str(tmp_path / "demo.duckdb"))
    app_path = Path(__file__).resolve().parents[2] / "src/jira_metric_detective/dashboard/app.py"
    app = AppTest.from_file(app_path)

    app.run()
    assert not app.exception
    assert "Load the richer fictional demo" in app.info[0].value

    app.button[0].click().run()
    assert not app.exception
    assert [tab.label for tab in app.tabs] == [
        "Overview",
        "Trends",
        "Flow analysis",
        "Issue explorer",
        "Data quality",
        "Definitions",
    ]
