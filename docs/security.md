# Security and privacy

The application only makes read operations to Jira. It logs no token and turns HTTP authentication failures into generic messages. Database files, raw data, exports, and `.env` are ignored by Git.

Run it with test or otherwise authorized data. Issue summaries may contain sensitive project context, so keep the local DuckDB file in an appropriate protected location. No external AI processing exists in this version.
