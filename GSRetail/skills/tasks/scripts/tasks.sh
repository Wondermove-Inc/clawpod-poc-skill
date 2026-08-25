#!/usr/bin/env bash
# Tasks API wrapper — Task CRUD, complete, search
# Usage: bash tasks.sh <command> [options]
set -euo pipefail

API="${ADMIN_API_URL:-http://admin-api:3000}"
AUTH=(-H "X-Gateway-Token: ${GATEWAY_TOKEN}" -H "X-Agent-Id: ${AGENT_ID}")

# Helper: make HTTP request with error handling (replaces curl -sf)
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
    # Unwrap .data wrapper if present
    if isinstance(d, dict) and 'data' in d and len([k for k in d if k not in ('data','meta','pagination','total','count')]) == 0:
        d = d['data']
    print(json.dumps(d, indent=4, ensure_ascii=False))
except json.JSONDecodeError:
    print(raw)
" 2>/dev/null || cat
}

usage() {
  cat <<EOF
Tasks CLI — Task management

Commands:
  list    [options]            List tasks
  create  [options]            Create a task
  get     <task-id>            Get task details
  update  <task-id> [options]  Update a task
  complete <task-id>           Mark task as done
  search  [options]            Search tasks

list options:
  --status <status>            Filter by status (todo, in-progress, done, etc.)
  --assignee <name>            Filter by assignee
  --priority <high|medium|low> Filter by priority
  --milestone <id>             Filter by milestone
  --parent <task-id>           Filter by parent task
  --labels <l1,l2>             Filter by labels (comma-separated)

create options (--title required):
  --title <text>               Task title (required, max 200 chars)
  --description <text>         Description
  --status <status>            Initial status
  --priority <high|medium|low> Priority
  --assignee <a1,a2>           Assignees (comma-separated)
  --reporter <name>            Reporter
  --labels <l1,l2>             Labels (comma-separated)
  --milestone <id>             Milestone ID
  --due-date <YYYY-MM-DD>      Due date
  --start-date <YYYY-MM-DD>    Start date
  --watchers <w1,w2>           Watchers (comma-separated)
  --parent <task-id>           Parent task ID
  --branch <name>              Git branch
  --dependencies <d1,d2>       Dependencies (comma-separated task IDs)
  --plan <text>                Implementation plan
  --notes <text>               Implementation notes
  --summary <text>             Final summary

update options:
  --title <text>               New title
  --description <text>         New description
  --status <status>            New status
  --priority <high|medium|low> New priority
  --assignee <a1,a2>           Replace assignees
  --reporter <name>            New reporter
  --labels <l1,l2>             Replace labels
  --add-labels <l1,l2>         Add labels
  --remove-labels <l1,l2>      Remove labels
  --milestone <id|null>        Set or clear milestone
  --due-date <date|null>       Set or clear due date
  --start-date <date|null>     Set or clear start date
  --watchers <w1,w2>           Replace watchers
  --dependencies <d1,d2>       Replace dependencies
  --add-deps <d1,d2>           Add dependencies
  --remove-deps <d1,d2>        Remove dependencies
  --plan <text>                Set implementation plan
  --notes <text>               Set implementation notes
  --summary <text>             Set final summary
  --branch <name>              Git branch

search options:
  --query <text>               Search query (required)
  --status <status>            Filter by status
  --priority <high|medium|low> Filter by priority
  --labels <l1,l2>             Filter by labels
  --limit <n>                  Max results
  --type <task|document|decision> Result type filter
EOF
  exit 1
}

cmd_list() {
  local params=""
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --status)    params+="&status=$2"; shift 2;;
      --assignee)  params+="&assignee=$2"; shift 2;;
      --priority)  params+="&priority=$2"; shift 2;;
      --milestone) params+="&milestone=$2"; shift 2;;
      --parent)    params+="&parentTaskId=$2"; shift 2;;
      --labels)    IFS=',' read -ra L <<< "$2"; for l in "${L[@]}"; do params+="&labels=$l"; done; shift 2;;
      *) echo "Unknown option: $1"; usage;;
    esac
  done
  params="${params#&}"
  api_call GET "${API}/tasks${params:+?${params}}" | pretty
}

cmd_create() {
  local json="{}"
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --title)        json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['title']='$2';print(json.dumps(d))"); shift 2;;
      --description)  json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['description']=sys.argv[1];print(json.dumps(d))" "$2"); shift 2;;
      --status)       json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['status']='$2';print(json.dumps(d))"); shift 2;;
      --priority)     json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['priority']='$2';print(json.dumps(d))"); shift 2;;
      --assignee)     json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['assignee']='$2'.split(',');print(json.dumps(d))"); shift 2;;
      --reporter)     json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['reporter']='$2';print(json.dumps(d))"); shift 2;;
      --labels)       json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['labels']='$2'.split(',');print(json.dumps(d))"); shift 2;;
      --milestone)    json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['milestone']='$2';print(json.dumps(d))"); shift 2;;
      --due-date)     json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['due_date']='$2';print(json.dumps(d))"); shift 2;;
      --start-date)   json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['start_date']='$2';print(json.dumps(d))"); shift 2;;
      --watchers)     json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['watchers']='$2'.split(',');print(json.dumps(d))"); shift 2;;
      --parent)       json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['parentTaskId']='$2';print(json.dumps(d))"); shift 2;;
      --branch)       json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['branch']='$2';print(json.dumps(d))"); shift 2;;
      --dependencies) json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['dependencies']='$2'.split(',');print(json.dumps(d))"); shift 2;;
      --plan)         json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['implementationPlan']=sys.argv[1];print(json.dumps(d))" "$2"); shift 2;;
      --notes)        json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['implementationNotes']=sys.argv[1];print(json.dumps(d))" "$2"); shift 2;;
      --summary)      json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['finalSummary']=sys.argv[1];print(json.dumps(d))" "$2"); shift 2;;
      *) echo "Unknown option: $1"; usage;;
    esac
  done
  api_call POST "${API}/tasks" -H "Content-Type: application/json" -d "$json" | pretty
}

cmd_get() {
  local id="$1"
  api_call GET "${API}/tasks/${id}" | pretty
}

cmd_update() {
  local id="$1"; shift
  local json="{}"
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --title)         json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['title']='$2';print(json.dumps(d))"); shift 2;;
      --description)   json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['description']=sys.argv[1];print(json.dumps(d))" "$2"); shift 2;;
      --status)        json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['status']='$2';print(json.dumps(d))"); shift 2;;
      --priority)      json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['priority']='$2';print(json.dumps(d))"); shift 2;;
      --assignee)      json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['assignee']='$2'.split(',');print(json.dumps(d))"); shift 2;;
      --reporter)      json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['reporter']='$2';print(json.dumps(d))"); shift 2;;
      --labels)        json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['labels']='$2'.split(',');print(json.dumps(d))"); shift 2;;
      --add-labels)    json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['addLabels']='$2'.split(',');print(json.dumps(d))"); shift 2;;
      --remove-labels) json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['removeLabels']='$2'.split(',');print(json.dumps(d))"); shift 2;;
      --milestone)     if [[ "$2" == "null" ]]; then json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['milestone']=None;print(json.dumps(d))"); else json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['milestone']='$2';print(json.dumps(d))"); fi; shift 2;;
      --due-date)      if [[ "$2" == "null" ]]; then json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['due_date']=None;print(json.dumps(d))"); else json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['due_date']='$2';print(json.dumps(d))"); fi; shift 2;;
      --start-date)    if [[ "$2" == "null" ]]; then json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['start_date']=None;print(json.dumps(d))"); else json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['start_date']='$2';print(json.dumps(d))"); fi; shift 2;;
      --watchers)      json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['watchers']='$2'.split(',');print(json.dumps(d))"); shift 2;;
      --dependencies)  json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['dependencies']='$2'.split(',');print(json.dumps(d))"); shift 2;;
      --add-deps)      json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['addDependencies']='$2'.split(',');print(json.dumps(d))"); shift 2;;
      --remove-deps)   json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['removeDependencies']='$2'.split(',');print(json.dumps(d))"); shift 2;;
      --plan)          json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['implementationPlan']=sys.argv[1];print(json.dumps(d))" "$2"); shift 2;;
      --notes)         json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['implementationNotes']=sys.argv[1];print(json.dumps(d))" "$2"); shift 2;;
      --summary)       json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['finalSummary']=sys.argv[1];print(json.dumps(d))" "$2"); shift 2;;
      --branch)        json=$(echo "$json" | python3 -c "import sys,json;d=json.load(sys.stdin);d['branch']='$2';print(json.dumps(d))"); shift 2;;
      *) echo "Unknown option: $1"; usage;;
    esac
  done
  api_call PUT "${API}/tasks/${id}" -H "Content-Type: application/json" -d "$json" | pretty
}

cmd_complete() {
  local id="$1"
  api_call POST "${API}/tasks/${id}/complete" | pretty
}

cmd_search() {
  local params=""
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --query)    params+="&query=$(python3 -c "import urllib.parse;print(urllib.parse.quote('$2'))")"; shift 2;;
      --status)   params+="&status=$2"; shift 2;;
      --priority) params+="&priority=$2"; shift 2;;
      --labels)   IFS=',' read -ra L <<< "$2"; for l in "${L[@]}"; do params+="&labels=$l"; done; shift 2;;
      --limit)    params+="&limit=$2"; shift 2;;
      --type)     params+="&type=$2"; shift 2;;
      *) echo "Unknown option: $1"; usage;;
    esac
  done
  params="${params#&}"
  api_call GET "${API}/tasks/search${params:+?${params}}" | pretty
}

# Main
[[ $# -lt 1 ]] && usage
CMD="$1"; shift
case "$CMD" in
  list)     cmd_list "$@";;
  create)   cmd_create "$@";;
  get)      cmd_get "$@";;
  update)   cmd_update "$@";;
  complete) cmd_complete "$@";;
  search)   cmd_search "$@";;
  help)     usage;;
  *)        echo "Unknown command: $CMD"; usage;;
esac
