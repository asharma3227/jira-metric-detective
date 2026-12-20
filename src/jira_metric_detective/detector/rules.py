from __future__ import annotations

from jira_metric_detective.models import Finding, MetricResult


def compare_metrics(previous: list[MetricResult], current: list[MetricResult], threshold_percent: float, evidence: dict[str, list[dict[str, object]]] | None = None) -> list[Finding]:
    old = {metric.metric_name: metric for metric in previous}
    findings: list[Finding] = []
    for metric in current:
        prior = old.get(metric.metric_name)
        if prior is None or prior.value is None or metric.value is None or prior.value == 0:
            continue
        change = 100 * (metric.value - prior.value) / prior.value
        if abs(change) < threshold_percent:
            continue
        direction = "increased" if change > 0 else "decreased"
        severity = "high" if abs(change) >= threshold_percent * 2 else "medium"
        findings.append(Finding(
            metric_name=metric.metric_name, severity=severity, previous_value=prior.value, current_value=metric.value,
            percent_change=change,
            description=(f"{metric.metric_name.replace('_', ' ')} {direction} by {abs(change):.1f}% "
                         f"({prior.value:.2f} → {metric.value:.2f}). This is an observed change, not proof of cause."),
            evidence=(evidence or {}).get(metric.metric_name, [])[:10],
        ))
    return findings
