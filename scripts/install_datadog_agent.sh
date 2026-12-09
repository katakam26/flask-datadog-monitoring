#!/usr/bin/env bash
# Installs the Datadog Agent on an Ubuntu EC2 instance and verifies it is running.
# Usage: DD_API_KEY=<your_api_key> DD_SITE=datadoghq.com ./scripts/install_datadog_agent.sh
# Never commit your API key to the repository.
set -euo pipefail

if [[ -z "${DD_API_KEY:-}" ]]; then
  echo "DD_API_KEY is not set. Generate one in Datadog: Organization Settings -> API Keys" >&2
  exit 1
fi

echo "==> Installing Datadog Agent"
DD_API_KEY="$DD_API_KEY" DD_SITE="${DD_SITE:-datadoghq.com}" \
  bash -c "$(curl -L https://install.datadoghq.com/scripts/install_script_agent7.sh)"

echo "==> Making sure the agent service is running"
sudo systemctl enable --now datadog-agent
sudo systemctl status datadog-agent --no-pager

echo "==> Agent status (look for 'API Key valid' and running checks)"
sudo datadog-agent status | head -40

echo "Done. The host should appear under Infrastructure -> Host Map within a few minutes."
