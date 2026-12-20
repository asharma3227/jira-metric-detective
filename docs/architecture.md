# Architecture

`Jira Cloud → read-only REST connector → normalized UTC records → DuckDB → metrics → rule-based detector → Streamlit / CSV`

The connector reads accessible projects, searches a selected project through JQL, and reads each issue’s changelog. Raw response data is deliberately not persisted by default. The normalizer creates deterministic event IDs (`changelog-id:item-index`) and sorts same-time events by that stable key. DuckDB deletes matching primary keys before inserting a sync batch, making repeated ingestion idempotent.

The metrics service accepts in-memory normalized records, so it is easy to test and has no Jira dependency. The detector only reports thresholded changes and includes the issue evidence used for the observation.
