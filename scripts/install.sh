#!/usr/bin/env bash
# One-shot install for backend + frontend.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "── Installing backend deps ─────────"
python -m pip install --upgrade pip
pip install -r "$ROOT/backend/requirements.txt"

echo "── Installing frontend deps ────────"
cd "$ROOT/frontend"
npm install

echo "✅ Done. Now run: ./scripts/dev.sh"
