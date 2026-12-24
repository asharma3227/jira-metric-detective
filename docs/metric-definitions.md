# Metric definitions

| Metric | Cohort / calculation | Key limitation |
| --- | --- | --- |
| Cycle time | Mean time from first active status to first subsequent done status, for completions in the period | Requires usable status changelog entries |
| Lead time | Mean time from Jira creation to first subsequent done status, for completions in the period | Does not model work created before Jira entry |
| Reopen rate | Completed-period issues later moving from a done state to another status | Requires a later recorded status transition |
| Review duration | Mean completed visits to a configured review state ending in the period | Open review visits are excluded |
| WIP | Issues whose latest known historical status at the period end is active | Issues with no prior status event are excluded |
| Median / P85 cycle time | Distribution summary of the configured cycle-time cohort | Small samples make percentiles directional only |
| Weekly throughput | Issues first reaching a configured done status, grouped by calendar week | Does not count later re-completions after a reopen |
| Aging WIP | Open active-status visits measured at the selected period end | Requires a visible entry into the current active status |
| Time in status | Mean, median, and P85 of closed, known visits ending in the period | Open and partial visits are excluded |
| Observed flow efficiency | Configured active-work time divided by known pre-completion workflow time | Partial status history yields a partial observed ratio, not total life-cycle efficiency |
| Weekly reopen trend | Unique issues moving from done to another status, grouped by week | Depends on recorded status transitions and uses first completions as the denominator |
| Issue-type mix | Counts and percentages of selected issue types | Uses current issue type, not a historical issue-type timeline |

All datetimes are converted to UTC. Status mappings are configuration, not assumptions. A period comparison is an observation; it does not establish a causal explanation. Historical sprint membership, estimate changes, priority history, and assignee history remain unavailable until their source histories can be collected reliably.
