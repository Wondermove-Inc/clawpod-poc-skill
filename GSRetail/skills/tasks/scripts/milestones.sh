#!/usr/bin/env bash
# Tasks API wrapper — Milestone CRUD
# Uses admin-api DB milestones (single source of truth)
# Usage: bash milestones.sh <command> [options]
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
Tasks CLI — Milestone management (DB-backed, single source of truth)

Commands:
  list                          List all milestones
  create  [options]             Create a milestone
  get     <milestone-id>        Get milestone details
  update  <milestone-id> [opts] Update a milestone
  delete  <milestone-id>        Delete a milestone

create options (--title required):
  --title <text>                Milestone title (required)
  --description <text>          Description
  --assignee <a1,a2>            Assignees (comma-separated)
  --reporter <name>             Reporter
  --start-date <YYYY-MM-DD>     Start date
  --due-date <YYYY-MM-DD>       Due date
  --status <open|closed>        Status (default: open)

update options:
  --title <text>                New title
  --name <text>                 New name (alias for --title)
  --description <text>          New description
  --assignee <a1,a2>            Replace assignees
  --reporter <name|null>        Set or clear reporter
  --start-date <date|null>      Set or clear start date
  --due-date <date|null>        Set or clear due date
  --status <open|closed>        Set status
EOF
  exit 1
}

# Milestones: use tasks-proxy /tasks/milestones (proxied to Tasks Pod, agent-accessible)
# Note: After CP-472, milestones will be DB-backed single source.
# For now, use tasks-proxy which handles both DB and Tasks Pod milestones.
cmd_list() {
  api_call GET "${API}/tasks/milestones" | pretty
}

cmd_create() {
  local json="{}"
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --title)       json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['title']=sys.argv[1];d['name']=sys.argv[1];print(json.dumps(d))" "$2"); shift 2;;
      --description) json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['description']=sys.argv[1];print(json.dumps(d))" "$2"); shift 2;;
      --assignee)    json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['assignee']='$2'.split(',');print(json.dumps(d))"); shift 2;;
      --reporter)    json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['reporter']='$2';print(json.dumps(d))"); shift 2;;
      --start-date)  json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['start_date']='$2';print(json.dumps(d))"); shift 2;;
      --due-date)    json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['due_date']='$2';print(json.dumps(d))"); shift 2;;
      --status)      json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['status']='$2';print(json.dumps(d))"); shift 2;;
      *) echo "Unknown option: $1"; usage;;
    esac
  done
  api_call POST "${API}/tasks/milestones" -H "Content-Type: application/json" -d "$json" | pretty
}

cmd_get() {
  local id="$1"
  api_call GET "${API}/tasks/milestones/${id}" | pretty
}

cmd_update() {
  local id="$1"; shift
  local json="{}"
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --title|--name) json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['title']=sys.argv[1];d['name']=sys.argv[1];print(json.dumps(d))" "$2"); shift 2;;
      --description)  json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['description']=sys.argv[1];print(json.dumps(d))" "$2"); shift 2;;
      --assignee)     json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['assignee']='$2'.split(',');print(json.dumps(d))"); shift 2;;
      --reporter)     if [[ "$2" == "null" ]]; then json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['reporter']=None;print(json.dumps(d))"); else json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['reporter']='$2';print(json.dumps(d))"); fi; shift 2;;
      --start-date)   if [[ "$2" == "null" ]]; then json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['start_date']=None;print(json.dumps(d))"); else json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['start_date']='$2';print(json.dumps(d))"); fi; shift 2;;
      --due-date)     if [[ "$2" == "null" ]]; then json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['due_date']=None;print(json.dumps(d))"); else json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['due_date']='$2';print(json.dumps(d))"); fi; shift 2;;
      --status)       json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['status']='$2';print(json.dumps(d))"); shift 2;;
      *) echo "Unknown option: $1"; usage;;
    esac
  done
  api_call PUT "${API}/tasks/milestones/${id}" -H "Content-Type: application/json" -d "$json" | pretty
}

cmd_delete() {
  local id="$1"
  api_call DELETE "${API}/tasks/milestones/${id}" | pretty
}

[[ $# -lt 1 ]] && usage
CMD="$1"; shift
case "$CMD" in
  list)   cmd_list "$@";;
  create) cmd_create "$@";;
  get)    cmd_get "$@";;
  update) cmd_update "$@";;
  delete) cmd_delete "$@";;
  help)   usage;;
  *)      echo "Unknown command: $CMD"; usage;;
esac
