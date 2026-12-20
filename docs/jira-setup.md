# Jira Cloud setup

1. Create a dedicated test account or use an approved test account.
2. Create an Atlassian API token in the account’s security settings.
3. Ensure the account can browse the target project; the tool does not need Jira write permission.
4. Set `JIRA_BASE_URL`, `JIRA_EMAIL`, and `JIRA_API_TOKEN` only in a local ignored environment file or shell session. If using `.env`, load it before CLI use with `set -a; source .env; set +a`.
5. Review `config.yaml` before analysis so status categories match the project workflow.

The supplied target site and suggested project key are `https://jirametrictest.atlassian.net` and `SCRUM`. No credentials were requested or used during implementation.
