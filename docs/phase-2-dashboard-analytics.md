# Phase 2: dashboard and delivery analytics

Phase 2 improves the local analysis experience without changing Jira authentication, extraction, or write behavior.

## Included

- A guided dashboard with overview, trends, flow analysis, issue explorer, data-quality, and definition views.
- Local filters for project, issue type, comparison period, and workflow mappings.
- Median and P85 cycle-time statistics, weekly throughput, aging WIP, time-in-status, flow efficiency, reopen trends, and issue-type distribution.
- Explicit data-quality indicators and transparent limitations.
- Richer fictional demo scenarios for safe exploration.

## Deliberately deferred to Phase 3

- Guided metric-investigation narratives and deeper evidence workflows.
- HTML/PDF reports, saved/shareable investigations, responsive polish, and accessibility hardening.
- Historical sprint, estimate, assignee, and priority analysis until their source history can be collected reliably.

## Principles

Every calculation remains local, read-only, and reproducible. Where Jira history cannot establish a fact, the UI must show an unavailable or partial result rather than infer one.
