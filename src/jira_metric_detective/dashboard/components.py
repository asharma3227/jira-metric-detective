"""Small reusable Streamlit presentation helpers."""
from __future__ import annotations

from collections.abc import Iterable
from typing import Any

import pandas as pd
import streamlit as st

from jira_metric_detective.models import MetricResult


def metric_frame(metrics: Iterable[MetricResult]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "metric": metric.metric_name.replace("_", " ").title(),
                "value": metric.value,
                "sample_size": metric.sample_size,
                "definition": metric.definition,
                "limitation": metric.limitations,
            }
            for metric in metrics
        ]
    )


def render_phase_banner(is_demo: bool) -> None:
    if is_demo:
        st.info("Demo mode · The dashboard uses fictional local data. Connect an authorized Jira project only when you are ready.")


def render_metric_cards(metrics: Iterable[MetricResult]) -> None:
    rows = list(metrics)
    columns = st.columns(min(len(rows), 5))
    for column, metric in zip(columns, rows):
        suffix = "%" if metric.metric_name.endswith("percent") else ""
        value = "—" if metric.value is None else f"{metric.value:.1f}{suffix}"
        column.metric(metric.metric_name.replace("_", " ").title(), value, help=metric.definition)


def dataframe(records: Iterable[dict[str, Any]], *, empty_message: str = "No data is available for this selection.") -> None:
    rows = list(records)
    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.caption(empty_message)
