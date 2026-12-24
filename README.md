# Jira Metric Detective

Local-first, evidence-driven historical analytics for Jira Cloud. The project reads Jira issues and changelog history, reconstructs delivery transitions, calculates transparent metrics, compares time periods, and links unusual changes back to issue-level evidence.

Maintained by [asharma3227](https://github.com/asharma3227).

It is **read-only**: it does not create, update, or delete Jira content. It does not send data to a hosted service or an LLM.

## What is included

- Jira Cloud REST v3 connector with Basic authentication, project discovery, rate-limit handling, and pagination.
- UTC-normalized issue and changelog records stored locally in DuckDB.
- Configurable cycle time, lead time, reopen rate, review duration, and WIP metrics.
- Deterministic period comparison and evidence-backed findings; correlations are explicitly not presented as causation.
- Rich fictional demo scenarios covering bottlenecks, reopens, multiple issue types, and aging work.
- A guided dashboard: Overview, Trends, Flow Analysis, Issue Explorer, Data Quality, and Metric Definitions.
- Median/P85 cycle-time distribution, weekly throughput, aging WIP, time-in-status, observed flow efficiency, reopen trends, and issue-type mix.

## Quick start

Requires Python 3.11+.

```bash
git clone <your-repository-url> jira-metric-detective
cd jira-metric-detective
./scripts/bootstrap-local.sh
source .venv/bin/activate
jmd demo
streamlit run src/jira_metric_detective/dashboard/app.py
```

The demo data is completely fictional. It is the safest way to explore the product and the full Phase 2 dashboard without Jira credentials.

## Connect the supplied Jira test site

Create an Atlassian API token for an account that has **Browse Projects** permission on `SCRUM`; do not share the token in chat, source control, logs, or screenshots. Create an ignored `.env` from `.env.example`, set the three Jira variables, load it into the current shell, then run:

```bash
cp .env.example .env
# Edit .env locally with your values, then load it only into this shell:
set -a; source .env; set +a
jmd sync SCRUM
```

Or enter the same values in the dashboard’s local-only connection form. The client uses the documented Jira Cloud REST v3 `/project/search`, `/search/jql`, and per-issue `/changelog` read endpoints. The search endpoint uses the current page-token pagination response. See Atlassian’s [REST API introduction](https://developer.atlassian.com/cloud/jira/platform/rest/v3/intro/), [project API](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-projects/), and [JQL search API](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-search/).

## Report and export

```bash
jmd report 2026-01-01 2026-01-29 2026-03-01 --output exports/findings.csv
```

Each result carries its definition, cohort size, and limitations. `sprint` is intentionally not reported as a historical metric yet: Jira issue fields alone can’t reliably reconstruct historical sprint membership for every configuration, and the tool refuses to invent it.

## Configure workflows

Copy `config.example.yaml` to `config.yaml` and adjust status names for the project’s workflow. The default maps `In Progress`, `Code Review`, and `In Testing` as active, `Code Review` as review, and `Done` as complete.

## Tests

```bash
pytest
```

## Security and limitations

- API tokens are read from the process environment or held only in Streamlit session memory; no credential is saved by the app.
- Local databases, raw data, exports, and `.env` are excluded by `.gitignore`.
- Only fields needed for the MVP are requested. Jira data remains local, but issue summaries may be sensitive—protect the local database accordingly.
- Metrics depend on accessible and complete changelog history. Incomplete history leads to exclusions and stated limitations.

See [Phase 2 scope](docs/phase-2-dashboard-analytics.md), [architecture](docs/architecture.md), [metric definitions](docs/metric-definitions.md), [Jira setup](docs/jira-setup.md), and [security](docs/security.md).

## Publish

The public repository is available at [asharma3227/jira-metric-detective](https://github.com/asharma3227/jira-metric-detective). See [the GitHub publishing guide](docs/github-publish.md) when creating a fork or publishing a derivative.
