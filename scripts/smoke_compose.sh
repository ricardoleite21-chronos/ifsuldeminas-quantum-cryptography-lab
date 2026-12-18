#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
export QUANTUM_PORT="${QUANTUM_PORT:-18766}"
compose=(docker compose --project-name quantum-lab-ci)
cleanup() {
  local status=$?
  "${compose[@]}" logs --no-color || true
  "${compose[@]}" down --remove-orphans || true
  exit "$status"
}
trap cleanup EXIT
"${compose[@]}" config --quiet
"${compose[@]}" up --build -d
for attempt in {1..60}; do
  response="$(curl --noproxy '*' -fsS --max-time 4 "http://127.0.0.1:${QUANTUM_PORT}/_stcore/health" 2>/dev/null || true)"
  if [[ "$response" == "ok" ]]; then
    "${compose[@]}" ps
    echo "PASS: container responde no endpoint /_stcore/health"
    exit 0
  fi
  sleep 2
done
exit 1
