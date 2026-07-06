#!/usr/bin/env bash
# Pre-run the 3 demo prompts so the video recording is smooth.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

for prompt in \
  "Summarize my Gmail into a daily Slack standup" \
  "Categorize my expenses from a CSV and flag anomalies" \
  "Find and summarize the top 5 AI papers on arxiv this week"; do
  echo "▶ $prompt"
  curl -s -X POST http://localhost:8000/api/build \
       -H "Content-Type: application/json" \
       -d "{\"prompt\": \"$prompt\"}" | jq
  sleep 5
done
echo "✅ Pre-build complete. Check ./downloads/"
