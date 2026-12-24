"""Sidebar controls for local data, cohort filters, and workflow mappings."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import streamlit as st

from jira_metric_detective.analytics import AnalysisPeriod
from jira_metric_detective.config import WorkflowConfig
from jira_metric_detective.connectors import JiraClient, JiraClientError, JiraCredentials
from jira_metric_detective.demo import analytics_demo_dataset
from jira_metric_detective.ingestion import extract_project
from jira_metric_detective.models import Issue, IssueEvent
from jira_metric_detective.storage import DuckDBStore

from .state import DashboardSelection, event_bounds, previous_period_for


@dataclass(frozen=True)
class DashboardControls:
    selection: DashboardSelection
    workflow: WorkflowConfig
    is_demo: bool


def render_data_source(db: DuckDBStore) -> bool:
    """Render the existing read-only source selector and return demo status."""
    is_demo = st.session_state.get("data_mode") == "demo"
    with st.sidebar:
        st.header("Data source")
        if st.button("Load richer fictional demo", use_container_width=True):
            issues, events = analytics_demo_dataset()
            db.upsert(issues, events)
            st.session_state["data_mode"] = "demo"
            is_demo = True
            st.success("Loaded fictional Phase 2 analytics data.")
        with st.expander("Sync Jira Cloud project"):
            st.caption("Credentials are used only for this local session and are never written by the app.")
            url = st.text_input("Jira site URL", value="https://jirametrictest.atlassian.net")
            email = st.text_input("Atlassian email")
            token = st.text_input("API token", type="password")
            project = st.text_input("Project key", value="SCRUM")
            if st.button("Read project", use_container_width=True):
                try:
                    with JiraClient(JiraCredentials(url, email, token)) as client:
                        result = extract_project(client, project)
                    db.upsert(result.issues, result.events)
                    st.session_state["data_mode"] = "jira"
                    is_demo = False
                    st.success(f"Read {len(result.issues)} issues and {len(result.events)} history entries.")
                    if result.failures:
                        st.warning(f"{len(result.failures)} issue(s) were skipped due to incomplete or inaccessible data.")
                except JiraClientError as error:
                    st.error(str(error))
    return is_demo


def _date_to_datetime(day: object) -> datetime:
    return datetime.combine(day, datetime.min.time(), tzinfo=UTC)  # type: ignore[arg-type]


def render_analysis_controls(project_key: str, issues: list[Issue], events: list[IssueEvent], workflow: WorkflowConfig) -> DashboardControls | None:
    lower, upper = event_bounds(events)
    lower_date = lower.date()
    upper_date = (upper - timedelta(days=1)).date()
    types = sorted({issue.issue_type for issue in issues if issue.issue_type})
    with st.sidebar:
        st.header("Analysis controls")
        selected_types = st.multiselect("Issue types", types, default=types, help="Filters all Phase 2 calculations to the selected work-item types.")
        selected_range = st.date_input(
            "Current period",
            value=(lower_date, upper_date),
            min_value=lower_date,
            max_value=upper_date,
            help="Both selected dates are included in the analysis period.",
        )
        if not isinstance(selected_range, tuple) or len(selected_range) != 2:
            st.warning("Choose both a start and end date.")
            return None
        try:
            current = AnalysisPeriod(
                _date_to_datetime(selected_range[0]),
                _date_to_datetime(selected_range[1] + timedelta(days=1)),
            )
            previous = previous_period_for(current)
        except ValueError:
            st.warning("Choose a period with a positive duration.")
            return None
        status_names = sorted({value for event in events for value in (event.old_value, event.new_value) if value})
        st.caption(f"Comparison baseline: {previous.start.date()} to {previous.end.date()}")
        active = st.multiselect("Active-work statuses", status_names, default=sorted(workflow.active_statuses))
        done = st.multiselect("Done statuses", status_names, default=sorted(workflow.done_statuses))
        review = st.multiselect("Review statuses", status_names, default=sorted(workflow.review_statuses))
        _render_saved_preset(current)
    return DashboardControls(
        selection=DashboardSelection(project_key, frozenset(selected_types), current, previous),
        workflow=WorkflowConfig(frozenset(active), frozenset(done), frozenset(review)),
        is_demo=st.session_state.get("data_mode") == "demo",
    )


def _render_saved_preset(current: AnalysisPeriod) -> None:
    st.caption("Comparison presets are held only in this browser session.")
    presets: dict[str, tuple[str, str]] = st.session_state.setdefault("comparison_presets", {})
    name = st.text_input("Save comparison as", placeholder="e.g. January delivery")
    if st.button("Save local preset", use_container_width=True) and name.strip():
        presets[name.strip()] = (current.start.date().isoformat(), current.end.date().isoformat())
        st.success(f"Saved '{name.strip()}' for this session.")
    if presets:
        st.selectbox("Saved session presets", list(presets), help="Saved dates are shown for reference; selecting one does not change the active period automatically.")
