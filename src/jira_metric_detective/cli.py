from __future__ import annotations

import argparse
from datetime import UTC, datetime

from jira_metric_detective.config import Settings
from jira_metric_detective.connectors import JiraClient, JiraCredentials
from jira_metric_detective.demo import analytics_demo_dataset
from jira_metric_detective.detector import compare_metrics, export_findings
from jira_metric_detective.ingestion import extract_project
from jira_metric_detective.metrics import calculate_all
from jira_metric_detective.storage import DuckDBStore


def _date(value: str) -> datetime:
    return datetime.fromisoformat(value).replace(tzinfo=UTC)


def main() -> None:
    parser = argparse.ArgumentParser(description="Read-only Jira Metric Detective")
    parser.add_argument("--config", default="config.yaml")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("demo", help="Load safe synthetic data into the local database")
    sync = commands.add_parser("sync", help="Extract a Jira project using local environment credentials")
    sync.add_argument("project_key")
    report = commands.add_parser("report", help="Compare two periods and export findings")
    report.add_argument("previous_start"); report.add_argument("current_start"); report.add_argument("current_end")
    report.add_argument("--output", default="exports/findings.csv")
    args = parser.parse_args()
    settings = Settings.from_yaml(args.config)
    store = DuckDBStore(settings.database_path)
    try:
        if args.command == "demo":
            issues, events = analytics_demo_dataset(); store.upsert(issues, events)
            print(f"Loaded {len(issues)} Phase 2 synthetic issues and {len(events)} events into {settings.database_path}.")
        elif args.command == "sync":
            import os
            credentials = JiraCredentials(os.environ.get("JIRA_BASE_URL", ""), os.environ.get("JIRA_EMAIL", ""), os.environ.get("JIRA_API_TOKEN", ""))
            with JiraClient(credentials) as client:
                result = extract_project(client, args.project_key)
            store.upsert(result.issues, result.events)
            print(f"Stored {len(result.issues)} issues and {len(result.events)} events. Failures: {len(result.failures)}")
        else:
            issues, events = store.issues(), store.events()
            previous, _ = calculate_all(issues, events, _date(args.previous_start), _date(args.current_start), settings.workflow)
            current, evidence = calculate_all(issues, events, _date(args.current_start), _date(args.current_end), settings.workflow)
            findings = compare_metrics(previous, current, settings.detective.change_threshold_percent, evidence)
            print(f"Exported {len(findings)} findings to {export_findings(findings, args.output)}")
    finally:
        store.close()


if __name__ == "__main__":
    main()
