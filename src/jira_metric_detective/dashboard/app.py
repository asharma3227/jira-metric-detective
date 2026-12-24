from __future__ import annotations

import streamlit as st

from jira_metric_detective.analytics import (
    build_analytics_snapshot,
    filter_issues_active_in_period,
    profile_data_quality,
    reconstruct_status_intervals,
)
from jira_metric_detective.config import Settings
from jira_metric_detective.storage import DuckDBStore

from jira_metric_detective.dashboard.components import render_phase_banner
from jira_metric_detective.dashboard.controls import render_analysis_controls, render_data_source
from jira_metric_detective.dashboard.explorer import render_data_quality, render_issue_explorer, render_metric_definitions
from jira_metric_detective.dashboard.flow import render_flow_analysis
from jira_metric_detective.dashboard.overview import render_overview
from jira_metric_detective.dashboard.state import filter_selection
from jira_metric_detective.dashboard.trends import render_trends


@st.cache_resource
def store(path: str) -> DuckDBStore:
    return DuckDBStore(path)


def main() -> None:
    st.set_page_config(page_title="Jira Metric Detective", page_icon="🔎", layout="wide")
    st.title("🔎 Jira Metric Detective")
    st.caption("Local, read-only Jira delivery analytics with transparent evidence and limitations.")
    settings = Settings.from_yaml("config.yaml")
    db = store(str(settings.database_path))
    is_demo = render_data_source(db)

    projects = db.project_keys()
    if not projects:
        st.info("Load the richer fictional demo to explore the dashboard. No Jira connection is required.")
        return
    with st.sidebar:
        project_key = st.selectbox("Project", projects)
    issues, events = db.issues(project_key), db.events(project_key)
    controls = render_analysis_controls(project_key, issues, events, settings.workflow)
    if controls is None:
        return
    render_phase_banner(is_demo or controls.is_demo)

    type_issues, type_events = filter_selection(issues, events, set(controls.selection.issue_types))
    current_issues = filter_issues_active_in_period(type_issues, controls.selection.current_period)
    current_ids = {issue.issue_id for issue in current_issues}
    current_events = [event for event in type_events if event.issue_id in current_ids]
    previous_issues = filter_issues_active_in_period(type_issues, controls.selection.previous_period)
    previous_ids = {issue.issue_id for issue in previous_issues}
    previous_events = [event for event in type_events if event.issue_id in previous_ids]
    current = build_analytics_snapshot(current_issues, current_events, controls.selection.current_period, controls.workflow)
    previous = build_analytics_snapshot(previous_issues, previous_events, controls.selection.previous_period, controls.workflow)
    intervals = reconstruct_status_intervals(current_issues, current_events, controls.selection.current_period.end)
    quality = profile_data_quality(current_issues, current_events, intervals, current.cycle_time_distribution.count)

    overview, trends, flow, explorer, quality_tab, definitions = st.tabs(
        ["Overview", "Trends", "Flow analysis", "Issue explorer", "Data quality", "Definitions"]
    )
    with overview:
        render_overview(current, previous, settings.detective.change_threshold_percent)
    with trends:
        render_trends(current)
    with flow:
        render_flow_analysis(current)
    with explorer:
        render_issue_explorer(current_issues, current_events, intervals)
    with quality_tab:
        render_data_quality(quality)
    with definitions:
        render_metric_definitions(list(current.metrics))


if __name__ == "__main__":
    main()
