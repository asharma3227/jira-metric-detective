"""Flow-analysis tab: status duration, aging work, and flow efficiency."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from jira_metric_detective.analytics import AnalyticsSnapshot


def render_flow_analysis(snapshot: AnalyticsSnapshot) -> None:
    st.subheader("Workflow bottlenecks")
    durations = pd.DataFrame(
        [
            {
                "status": row.status,
                "completed visits": row.visits,
                "mean days": row.mean_days,
                "median days": row.median_days,
                "P85 days": row.p85_days,
            }
            for row in snapshot.status_durations
        ]
    )
    if durations.empty:
        st.caption("No complete, known status visits ended in this period.")
    else:
        durations = durations.sort_values("mean days", ascending=False)
        st.bar_chart(durations.set_index("status")[["mean days", "P85 days"]], use_container_width=True)
        st.dataframe(durations, use_container_width=True, hide_index=True)
        st.caption("Open and partial visits are excluded from duration statistics rather than estimated.")

    left, right = st.columns(2)
    with left:
        st.subheader("Aging work in progress")
        aging = pd.DataFrame(
            [
                {
                    "issue": row.issue_key,
                    "current status": row.status,
                    "entered status": row.entered_at.date(),
                    "age (days)": round(row.age_days, 1),
                }
                for row in snapshot.aging_wip
            ]
        )
        if aging.empty:
            st.caption("No active work with a visible status entry was found at the period end.")
        else:
            st.dataframe(aging, use_container_width=True, hide_index=True)
    with right:
        st.subheader("Observed flow efficiency")
        efficiency = pd.DataFrame(
            [
                {
                    "issue": row.issue_key,
                    "active days": round(row.active_days, 1),
                    "observed days": round(row.observed_days, 1),
                    "efficiency %": round(row.efficiency_percent, 1),
                    "partial history": row.is_partial,
                }
                for row in snapshot.flow_items
            ]
        )
        if efficiency.empty:
            st.caption("No completed issue has enough observed workflow history for flow efficiency.")
        else:
            st.dataframe(efficiency, use_container_width=True, hide_index=True)
            st.caption("Partial history means the ratio describes only the known workflow segment.")
