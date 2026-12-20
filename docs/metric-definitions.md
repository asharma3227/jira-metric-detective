# Metric definitions

| Metric | Cohort / calculation | Key limitation |
| --- | --- | --- |
| Cycle time | Mean time from first active status to first subsequent done status, for completions in the period | Requires usable status changelog entries |
| Lead time | Mean time from Jira creation to first subsequent done status, for completions in the period | Does not model work created before Jira entry |
| Reopen rate | Completed-period issues later moving from a done state to another status | Requires a later recorded status transition |
| Review duration | Mean completed visits to a configured review state ending in the period | Open review visits are excluded |
| WIP | Issues whose latest known historical status at the period end is active | Issues with no prior status event are excluded |

All datetimes are converted to UTC. Status mappings are configuration, not assumptions. A period comparison is an observation; it does not establish a causal explanation.
