from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pandas as pd
import streamlit as st

from jira_metric_detective.config import Settings
from jira_metric_detective.connectors import JiraClient, JiraClientError, JiraCredentials
from jira_metric_detective.demo import synthetic_dataset
from jira_metric_detective.detector import compare_metrics
from jira_metric_detective.ingestion import extract_project
from jira_metric_detective.metrics import calculate_all
from jira_metric_detective.storage import DuckDBStore


def _dt(day: object) -> datetime:
    return datetime.combine(day, datetime.min.time(), tzinfo=UTC)  # type: ignore[arg-type]


@st.cache_resource
def store(path: str) -> DuckDBStore:
    return DuckDBStore(path)


def main() -> None:
    st.set_page_config(page_title="Jira Metric Detective", page_icon="🔎", layout="wide")
    st.title("🔎 Jira Metric Detective")
    st.caption("Read-only, local-first Jira Cloud historical analytics. Findings show associations, not proven causes.")
    settings = Settings.from_yaml("config.yaml")
    db = store(str(settings.database_path))

    with st.sidebar:
        st.header("Data source")
        if st.button("Load synthetic demo", use_container_width=True):
            issues, events = synthetic_dataset(); db.upsert(issues, events); st.success("Synthetic demo loaded.")
        with st.expander("Sync Jira Cloud project"):
            st.caption("Credentials are used only for this local session and are never stored by the app.")
            url = st.text_input("Jira site URL", value="https://jirametrictest.atlassian.net")
            email = st.text_input("Atlassian email")
            token = st.text_input("API token", type="password")
            project = st.text_input("Project key", value="SCRUM")
            if st.button("Read project", use_container_width=True):
                try:
                    with JiraClient(JiraCredentials(url, email, token)) as client:
                        result = extract_project(client, project)
                    db.upsert(result.issues, result.events)
                    st.success(f"Read {len(result.issues)} issues and {len(result.events)} history entries.")
                    if result.failures:
                        st.warning(f"{len(result.failures)} issue(s) were skipped; inspect the application log locally.")
                except JiraClientError as error:
                    st.error(str(error))

    projects = db.project_keys()
    if not projects:
        st.info("Load the synthetic demo or sync a Jira project to begin. No Jira data leaves this machine.")
        return
    project = st.selectbox("Project", projects)
    issues, events = db.issues(project), db.events(project)
    event_dates = [event.changed_at.date() for event in events]
    lower = min(event_dates) if event_dates else datetime.now(UTC).date() - timedelta(days=30)
    upper = max(event_dates) + timedelta(days=1) if event_dates else datetime.now(UTC).date()
    previous_start, current_start, current_end = st.columns(3)
    with previous_start: prior_start = st.date_input("Previous period starts", value=lower, min_value=lower, max_value=upper)
    with current_start: present_start = st.date_input("Current period starts", value=lower + (upper - lower) / 2, min_value=lower, max_value=upper)
    with current_end: present_end = st.date_input("Current period ends", value=upper, min_value=lower, max_value=upper)
    if not (prior_start < present_start < present_end):
        st.warning("Choose consecutive, non-empty comparison periods.")
        return
    previous, _ = calculate_all(issues, events, _dt(prior_start), _dt(present_start), settings.workflow)
    current, evidence = calculate_all(issues, events, _dt(present_start), _dt(present_end), settings.workflow)
    findings = compare_metrics(previous, current, settings.detective.change_threshold_percent, evidence)
    cards = st.columns(len(current))
    for column, metric in zip(cards, current):
        value = "—" if metric.value is None else f"{metric.value:.1f}" + ("%" if metric.metric_name.endswith("percent") else "")
        column.metric(metric.metric_name.replace("_", " ").title(), value, help=metric.definition)
    st.subheader("Metric investigation")
    if findings:
        for finding in findings:
            with st.expander(f"{finding.severity.upper()} · {finding.metric_name.replace('_', ' ')}"):
                st.write(finding.description)
                if finding.evidence:
                    st.dataframe(pd.DataFrame(finding.evidence), use_container_width=True, hide_index=True)
    else:
        st.success("No configured metric changes exceeded the alert threshold.")
    st.subheader("Metric definitions and limitations")
    st.dataframe(pd.DataFrame([{"metric": r.metric_name, "sample_size": r.sample_size, "definition": r.definition, "limitation": r.limitations} for r in current]), use_container_width=True, hide_index=True)
    with st.expander("Normalized historical evidence"):
        st.dataframe(pd.DataFrame([event.row() for event in events]), use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
