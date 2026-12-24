"""Evidence, data-quality, and definition views for the local dashboard."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from jira_metric_detective.models import DataQualityResult, Issue, IssueEvent, MetricResult, StatusInterval

from .components import metric_frame


def render_issue_explorer(issues: list[Issue], events: list[IssueEvent], intervals: list[StatusInterval]) -> None:
    st.subheader("Issue explorer")
    if not issues:
        st.info("No issues match the selected filters.")
        return
    by_key = {issue.issue_key: issue for issue in issues}
    selected_key = st.selectbox("Inspect issue", sorted(by_key), help="View raw local history and reconstructed workflow intervals.")
    issue = by_key[selected_key]
    details = pd.DataFrame(
        [
            {
                "issue": issue.issue_key,
                "type": issue.issue_type,
                "created": issue.created_at,
                "resolved": issue.resolved_at,
                "current status": issue.current_status,
                "summary": issue.summary,
            }
        ]
    )
    st.dataframe(details, use_container_width=True, hide_index=True)
    left, right = st.columns(2)
    with left:
        st.markdown("**Recorded status changes**")
        history = [
            {
                "changed": event.changed_at,
                "from": event.old_value,
                "to": event.new_value,
            }
            for event in events
            if event.issue_id == issue.issue_id and event.field_name.lower() == "status"
        ]
        _table(history, "No recorded status changes are available.")
    with right:
        st.markdown("**Reconstructed status visits**")
        visits = [
            {
                "status": interval.status,
                "entered": interval.entered_at,
                "exited": interval.exited_at,
                "days": interval.duration_days,
                "complete": interval.is_complete,
                "partial": interval.is_partial,
            }
            for interval in intervals
            if interval.issue_id == issue.issue_id
        ]
        _table(visits, "No reconstructable status intervals are available.")


def render_data_quality(results: list[DataQualityResult]) -> None:
    st.subheader("Data quality and limitations")
    icons = {"good": "✅", "warning": "⚠️", "unavailable": "◌"}
    for result in results:
        with st.expander(f"{icons[result.status]} {result.check_name}", expanded=result.status != "good"):
            st.write(result.message)
            st.caption(f"Affected records: {result.affected_records} of {result.total_records}")
            if result.recommendation:
                st.info(result.recommendation)


def render_metric_definitions(metrics: list[MetricResult]) -> None:
    st.subheader("Metric definitions")
    st.dataframe(metric_frame(metrics), use_container_width=True, hide_index=True)


def _table(rows: list[dict[str, object]], empty_message: str) -> None:
    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.caption(empty_message)
