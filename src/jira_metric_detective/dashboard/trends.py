"""Trend tab: throughput, reopens, and work-item mix."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from jira_metric_detective.analytics import AnalyticsSnapshot


def render_trends(snapshot: AnalyticsSnapshot) -> None:
    st.subheader("Weekly throughput")
    throughput = pd.DataFrame(
        [{"week": row.week_start.date(), "completed issues": row.completed_count} for row in snapshot.throughput]
    ).set_index("week")
    st.bar_chart(throughput, use_container_width=True)
    st.caption("Each issue is counted once, in the week it first reaches a configured done status.")

    left, right = st.columns(2)
    with left:
        st.subheader("Reopen pattern")
        reopens = pd.DataFrame(
            [
                {
                    "week": row.week_start.date(),
                    "reopened issues": row.reopened_count,
                    "first completions": row.completed_count,
                }
                for row in snapshot.reopen_trend
            ]
        ).set_index("week")
        st.line_chart(reopens, use_container_width=True)
        st.caption("A reopen is a recorded transition from a configured done status to another status.")
    with right:
        st.subheader("Work-item mix")
        issue_types = pd.DataFrame(
            [{"issue type": row.issue_type, "issues": row.count, "share": row.percent} for row in snapshot.issue_type_mix]
        )
        if issue_types.empty:
            st.caption("No issue-type data is available for this selection.")
        else:
            st.bar_chart(issue_types.set_index("issue type")[["issues"]], use_container_width=True)
            st.dataframe(issue_types, use_container_width=True, hide_index=True)
