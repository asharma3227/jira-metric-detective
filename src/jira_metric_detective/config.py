from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class WorkflowConfig:
    active_statuses: frozenset[str] = frozenset({"In Progress", "Code Review", "In Testing"})
    done_statuses: frozenset[str] = frozenset({"Done"})
    review_statuses: frozenset[str] = frozenset({"Code Review"})


@dataclass(frozen=True)
class DetectiveConfig:
    change_threshold_percent: float = 25.0


@dataclass(frozen=True)
class Settings:
    database_path: Path = Path("data/jira_metric_detective.duckdb")
    workflow: WorkflowConfig = field(default_factory=WorkflowConfig)
    detective: DetectiveConfig = field(default_factory=DetectiveConfig)

    @classmethod
    def from_yaml(cls, path: str | Path | None = None) -> "Settings":
        source: dict[str, Any] = {}
        if path and Path(path).exists():
            source = yaml.safe_load(Path(path).read_text()) or {}
        workflow = source.get("workflow", {})
        detective = source.get("detective", {})
        return cls(
            database_path=Path(os.getenv("JMD_DATABASE_PATH", source.get("database_path", "data/jira_metric_detective.duckdb"))),
            workflow=WorkflowConfig(
                active_statuses=frozenset(workflow.get("active_statuses", WorkflowConfig().active_statuses)),
                done_statuses=frozenset(workflow.get("done_statuses", WorkflowConfig().done_statuses)),
                review_statuses=frozenset(workflow.get("review_statuses", WorkflowConfig().review_statuses)),
            ),
            detective=DetectiveConfig(float(detective.get("change_threshold_percent", 25))),
        )
