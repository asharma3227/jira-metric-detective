# Jira Metric Detective — implementation brief

This project implements the supplied product proposal as a local-first, read-only Jira Cloud MVP. It extracts issues and changelog entries, normalizes them to UTC, stores them in DuckDB, calculates transparent delivery metrics, compares periods, and links findings to underlying issue history.

The implementation deliberately does **not** modify Jira, submit credentials to any third party, infer unavailable history, or claim that correlation establishes causation. Live Jira access requires a user-provided Atlassian API token; the synthetic demo is safe to run without one.

The source email remains the original long-form proposal. This brief records the approved local implementation scope.
