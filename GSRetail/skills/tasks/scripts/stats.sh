#!/usr/bin/env bash
# Tasks API wrapper — Statistics
# Usage: bash stats.sh [show]
set -euo pipefail

API="${ADMIN_API_URL:-http://admin-api:3000}"
AUTH=(-H "X-Gateway-Token: ${GATEWAY_TOKEN}" -H "X-Agent-Id: ${AGENT_ID}")

# Helper: make HTTP request with error handling
api_call() {
  local method="${1:-GET}"; shift
  local url="$1"; shift
  local tmpfile
  tmpfile=$(mktemp)
  local http_code
  http_code=$(curl -s -o "$tmpfile" -w "%{http_code}" "$url" "${AUTH[@]}" "$@")
  if [[ "$http_code" -ge 200 && "$http_code" -lt 300 ]]; then
    cat "$tmpfile"
    rm -f "$tmpfile"
    return 0
  else
    echo "Error: HTTP $http_code" >&2
    cat "$tmpfile" >&2
    rm -f "$tmpfile"
    return 1
  fi
}

pretty() {
  python3 -c "
import sys, json
try:
    raw = sys.stdin.read()
    if not raw.strip():
        print('(empty response)')
        sys.exit(0)
    d = json.loads(raw)
    if isinstance(d, dict) and 'data' in d and len([k for k in d if k not in ('data','meta','pagination','total','count')]) == 0:
        d = d['data']
    print(json.dumps(d, indent=4, ensure_ascii=False))
except json.JSONDecodeError:
    print(raw)
" 2>/dev/null || cat
}

usage() {
  cat <<EOF
Tasks CLI — Statistics

Commands:
  show    Show project statistics (task counts, status breakdown, etc.)

EOF
  exit 1
}

cmd_show() {
  api_call GET "${API}/tasks/statistics" | pretty
}

CMD="${1:-show}"
case "$CMD" in
  show) cmd_show;;
  help) usage;;
  *)    echo "Unknown command: $CMD"; usage;;
esac
