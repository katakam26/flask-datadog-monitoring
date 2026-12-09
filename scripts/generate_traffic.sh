#!/usr/bin/env bash
# Sends a mix of normal, slow and failing requests so dashboards and APM have data to show.
set -uo pipefail
URL="${1:-http://localhost:5000}"
ROUNDS="${2:-20}"

for i in $(seq 1 "$ROUNDS"); do
  curl -s -o /dev/null -w "GET /          %{http_code}\n" "$URL/"
  curl -s -o /dev/null -w "GET /compute   %{http_code}\n" "$URL/compute"
  curl -s -o /dev/null -w "POST /api/data %{http_code}\n" -X POST "$URL/api/data" \
       -H "Content-Type: application/json" -d "{\"reading\": $i}"
  if (( i % 5 == 0 )); then
    curl -s -o /dev/null -w "GET /error     %{http_code}\n" "$URL/error"
  fi
  sleep 1
done
