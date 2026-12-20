from __future__ import annotations

import csv
from dataclasses import asdict
from pathlib import Path

from jira_metric_detective.models import Finding


def export_findings(findings: list[Finding], destination: str | Path) -> Path:
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["metric_name", "severity", "previous_value", "current_value", "percent_change", "description", "evidence"])
        writer.writeheader()
        for finding in findings:
            row = asdict(finding)
            row["evidence"] = "; ".join(str(item) for item in finding.evidence)
            writer.writerow(row)
    return path
