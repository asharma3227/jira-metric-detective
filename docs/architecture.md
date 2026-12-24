# Architecture

`Jira Cloud → read-only REST connector → normalized UTC records → DuckDB → metrics + local analytics → rule-based detector → Streamlit / CSV`

The connector reads accessible projects, searches a selected project through JQL, and reads each issue’s changelog. Raw response data is deliberately not persisted by default. The normalizer creates deterministic event IDs (`changelog-id:item-index`) and sorts same-time events by that stable key. DuckDB deletes matching primary keys before inserting a sync batch, making repeated ingestion idempotent.

The metrics service accepts in-memory normalized records, so it is easy to test and has no Jira dependency. The detector only reports thresholded changes and includes the issue evidence used for the observation.

## Phase 2 analytics layer

The analytics layer reconstructs known workflow intervals from status changelogs. It then calculates distribution percentiles, weekly throughput, aging WIP, time in status, observed flow efficiency, reopen trends, and issue-type mix. It never fills missing history with estimates: partial and open intervals are visible in the dashboard and excluded from duration aggregates.

The Streamlit presentation layer consumes one analytics snapshot for the selected project, issue-type cohort, workflow mapping, and time period. Its tabs separate high-level delivery health from trends, flow analysis, issue evidence, data quality, and metric definitions.
