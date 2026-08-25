#!/usr/bin/env bash
# Tasks API wrapper — Task & Milestone comments
# Usage: bash comments.sh <command> [options]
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
  if [[ "$method" == "GET" ]]; then
    http_code=$(curl -s -o "$tmpfile" -w "%{http_code}" "$url" "${AUTH[@]}" "$@")
  else
    http_code=$(curl -s -o "$tmpfile" -w "%{http_code}" -X "$method" "$url" "${AUTH[@]}" "$@")
  fi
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

# Helper: pretty-print JSON, unwrap .data wrapper if present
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
Tasks CLI — Comments management

Commands:
  task-list      <task-id>                List comments on a task
  task-add       <task-id> --content <text>  Add comment to a task
  milestone-list <milestone-id>           List comments on a milestone
  milestone-add  <milestone-id> --content <text>  Add comment to a milestone

Options:
  --content <text>   Comment text (required for add commands)
EOF
  exit 1
}

cmd_task_list() {
  local id="$1"
  api_call GET "${API}/task-comments/${id}" | pretty
}

cmd_task_add() {
  local id="$1"; shift
  local content=""
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --content) content="$2"; shift 2;;
      *) echo "Unknown option: $1"; usage;;
    esac
  done
  [[ -z "$content" ]] && echo "Error: --content is required" && exit 1
  local json
  json=$(python3 -c "import json,sys;print(json.dumps({'content':sys.argv[1]}))" "$content")
  api_call POST "${API}/task-comments/${id}" -H "Content-Type: application/json" -d "$json" | pretty
}

cmd_milestone_list() {
  local id="$1"
  api_call GET "${API}/milestone-comments/${id}" | pretty
}

cmd_milestone_add() {
  local id="$1"; shift
  local content=""
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --content) content="$2"; shift 2;;
      *) echo "Unknown option: $1"; usage;;
    esac
  done
  [[ -z "$content" ]] && echo "Error: --content is required" && exit 1
  local json
  json=$(python3 -c "import json,sys;print(json.dumps({'content':sys.argv[1]}))" "$content")
  api_call POST "${API}/milestone-comments/${id}" -H "Content-Type: application/json" -d "$json" | pretty
}

[[ $# -lt 1 ]] && usage
CMD="$1"; shift
case "$CMD" in
  task-list)      cmd_task_list "$@";;
  task-add)       cmd_task_add "$@";;
  milestone-list) cmd_milestone_list "$@";;
  milestone-add)  cmd_milestone_add "$@";;
  help)           usage;;
  *)              echo "Unknown command: $CMD"; usage;;
esac
