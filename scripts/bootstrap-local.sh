#!/usr/bin/env bash
# Create an isolated local environment without requiring uv.
set -euo pipefail

project_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"

if command -v python3.11 >/dev/null 2>&1; then
  python_cmd="$(command -v python3.11)"
elif command -v python3 >/dev/null 2>&1 && python3 -c 'import sys; raise SystemExit(not (sys.version_info >= (3, 11)))'; then
  python_cmd="$(command -v python3)"
else
  echo "Python 3.11 or later is required. On macOS with Homebrew, run: brew install python@3.11" >&2
  exit 1
fi

echo "Creating local environment with $($python_cmd --version)"
"$python_cmd" -m venv --clear "$project_dir/.venv"
"$project_dir/.venv/bin/python" -m pip install --upgrade pip
"$project_dir/.venv/bin/python" -m pip install -e "$project_dir[dev]"

echo
echo "Setup complete. Run:"
echo "  source $project_dir/.venv/bin/activate"
echo "  jmd demo"
echo "  streamlit run src/jira_metric_detective/dashboard/app.py"
