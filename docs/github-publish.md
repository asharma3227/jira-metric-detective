# Publish to GitHub

The repository contains no credentials, databases, exports, or raw Jira data. Before publishing a fork or derivative, review `git status` and create an empty GitHub repository under your own account or organization.

```bash
git add .
git commit -m "Initial release of Jira Metric Detective"
git branch -M main
git remote add origin https://github.com/asharma32/jira-metric-detective.git
git push -u origin main
```

GitHub will ask you to authenticate in the browser, through Git Credential Manager, or with a personal access token. Use a fine-grained token limited to this repository with **Contents: Read and write** permission if HTTPS credential authentication is needed. Never use the Jira API token for GitHub.
