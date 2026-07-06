#!/usr/bin/env bash
# Start both backend + frontend in dev mode.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [ ! -f backend/.env ]; then
  echo "⚠️  No backend/.env — copying .env.example. Fill in GOOGLE_API_KEY!"
  cp backend/.env.example backend/.env
fi

# start backend
( cd "$ROOT" && python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000 ) &
BACK_PID=$!

# start frontend
( cd "$ROOT/frontend" && npm run dev ) &
FRONT_PID=$!

trap "kill $BACK_PID $FRONT_PID 2>/dev/null || true" EXIT
wait
