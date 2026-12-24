"""Overview tab: delivery health, distribution shape, and period comparison."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from jira_metric_detective.analytics import AnalyticsSnapshot
from jira_metric_detective.detector import compare_metrics

from .components import render_metric_cards


def render_overview(current: AnalyticsSnapshot, previous: AnalyticsSnapshot, threshold_percent: float) -> None:
    st.subheader("Delivery health")
    render_metric_cards(current.metrics)

    distribution = current.cycle_time_distribution
    first, second, third, fourth = st.columns(4)
    first.metric("Median cycle time", _days(distribution.median), help="Middle completed issue; less sensitive to extreme values than the mean.")
    second.metric("P85 cycle time", _days(distribution.p85), help="85% of sampled completed issues were at or below this duration.")
    third.metric("Cycle-time sample", str(distribution.count))
    fourth.metric("Observed flow efficiency", _percent(current.average_flow_efficiency), help="Active-work time as a share of known pre-completion workflow time.")

    st.subheader("What changed?")
    findings = compare_metrics(
        list(previous.metrics),
        list(current.metrics),
        threshold_percent,
        {"cycle_time_days": list(current.cycle_time_evidence)},
    )
    if findings:
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "severity": finding.severity,
                        "metric": finding.metric_name.replace("_", " ").title(),
                        "change": _percent(finding.percent_change),
                        "observation": finding.description,
                    }
                    for finding in findings
                ]
            ),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.success("No configured metric change exceeded the investigation threshold.")
    st.caption("Changes are observations. They identify where to investigate; they do not establish cause.")


def _days(value: float | None) -> str:
    return "—" if value is None else f"{value:.1f} days"


def _percent(value: float | None) -> str:
    return "—" if value is None else f"{value:.1f}%"
