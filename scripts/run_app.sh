#!/usr/bin/env bash
# Sets up a virtual environment and runs the Flask app with Datadog APM tracing.
set -euo pipefail
cd "$(dirname "$0")/.."

python3 -m venv .venv
source .venv/bin/activate
pip install -q -r requirements.txt

export DD_SERVICE="flask-monitoring-app"
export DD_ENV="${DD_ENV:-dev}"
export DD_LOGS_INJECTION=true

ddtrace-run python app.py
