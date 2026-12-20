#!/usr/bin/env bash
# Smoke приёмки backend §11 (CI-friendly подмножество pytest).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
echo "§11 acceptance: trial, expired, org isolation, billing webhook (HMAC + API confirm), mock owner"
exec poetry run pytest -q -m acceptance "$@"