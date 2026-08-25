#!/usr/bin/env bash
# Tasks API wrapper — GitHub link management
# Usage: bash github-links.sh <command> [options]
set -euo pipefail

API="${ADMIN_API_URL:-http://admin-api:3000}"
AUTH=(-H "X-Gateway-Token: ${GATEWAY_TOKEN}" -H "X-Agent-Id: ${AGENT_ID}")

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
Tasks CLI — GitHub Links management

Commands:
  list   <task-id>             List GitHub links for a task
  add    <task-id> [options]   Add a GitHub link to a task
  delete <task-id> <link-id>   Delete a GitHub link

add options:
  --repo-owner <owner>         Repository owner (required)
  --repo-name <name>           Repository name (required)
  --issue-number <n>           Issue/PR number (required)
  --type <issue|pr>            Link type (required)
  --title <text>               Title
  --state <open|closed|merged> State
  --url <url>                  URL
EOF
  exit 1
}

cmd_list() {
  local id="$1"
  api_call GET "${API}/task-github/${id}" | pretty
}

cmd_add() {
  local id="$1"; shift
  local json="{}"
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --repo-owner)    json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['repoOwner']='$2';print(json.dumps(d))"); shift 2;;
      --repo-name)     json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['repoName']='$2';print(json.dumps(d))"); shift 2;;
      --issue-number)  json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['issueNumber']=$2;print(json.dumps(d))"); shift 2;;
      --type)          json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['type']='$2';print(json.dumps(d))"); shift 2;;
      --title)         json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['title']=sys.argv[1];print(json.dumps(d))" "$2"); shift 2;;
      --state)         json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['state']='$2';print(json.dumps(d))"); shift 2;;
      --url)           json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['url']=sys.argv[1];print(json.dumps(d))" "$2"); shift 2;;
      *) echo "Unknown option: $1"; usage;;
    esac
  done
  api_call POST "${API}/task-github/${id}" -H "Content-Type: application/json" -d "$json" | pretty
}

cmd_delete() {
  local task_id="$1"
  local link_id="$2"
  api_call DELETE "${API}/task-github/${task_id}/${link_id}" | pretty
}

[[ $# -lt 1 ]] && usage
CMD="$1"; shift
case "$CMD" in
  list)   cmd_list "$@";;
  add)    cmd_add "$@";;
  delete) cmd_delete "$@";;
  help)   usage;;
  *)      echo "Unknown command: $CMD"; usage;;
esac
