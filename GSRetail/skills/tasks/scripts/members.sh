#!/usr/bin/env bash
# Organization members & validation helpers
# Usage: bash members.sh <command> [options]
# Provides agent/user listing for accurate assignee/reporter/watcher input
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
Members CLI — Organization members & validation

Commands:
  agents                List all agents in the organization (for task assignee/reporter/watcher)
  users                 List all human users in the organization (for milestone reporter)
  milestones            List all milestones (for task milestone field)
  validate              Show required fields and allowed values

Usage examples:
  bash members.sh agents          # → agent slugs for assignee/reporter/watcher
  bash members.sh users           # → human users for milestone reporter
  bash members.sh milestones      # → milestone names/IDs for task milestone
  bash members.sh validate        # → field rules summary
EOF
  exit 1
}

cmd_agents() {
  echo "=== Organization Agents (for task assignee/reporter/watcher) ==="
  # exclude param triggers org lookup; we add self back in the output
  api_call GET "${API}/internal/agents/discoverable?exclude=${AGENT_ID}" | python3 -c "
import sys, json
try:
    raw = sys.stdin.read()
    d = json.loads(raw)
    agents = d if isinstance(d, list) else d.get('agents', d.get('data', []))
    # Add self (excluded from discoverable query)
    import os
    self_slug = os.environ.get('AGENT_ID', '')
    if self_slug and not any(a.get('agent_id') == self_slug for a in agents):
        agents.insert(0, {'agent_id': self_slug, 'name': self_slug.title(), 'role': '(self)', 'status': 'running'})
    if not agents:
        print('No agents found.')
        sys.exit(0)
    print(f'Total: {len(agents)} agents\n')
    print(f'{\"Slug\":<20} {\"Name\":<25} {\"Role\":<30} {\"Status\":<10}')
    print('-' * 85)
    for a in agents:
        slug = a.get('agent_id', a.get('slug', '?'))
        name = a.get('name', '?')
        role = a.get('role', '?')[:28]
        status = a.get('status', '?')
        print(f'{slug:<20} {name:<25} {role:<30} {status:<10}')
except Exception as e:
    print(f'Parse error: {e}', file=sys.stderr)
    print(raw)
"
}

cmd_users() {
  echo "=== Organization Users (for milestone reporter) ==="
  api_call GET "${API}/tasks/members/users" | python3 -c "
import sys, json
try:
    raw = sys.stdin.read()
    d = json.loads(raw)
    users = d if isinstance(d, list) else d.get('data', [])
    if not users:
        print('No human users found.')
        sys.exit(0)
    print(f'Total: {len(users)} users\n')
    print(f'{\"Name\":<25} {\"Email\":<35} {\"ID\":<10}')
    print('-' * 70)
    for u in users:
        name = u.get('name', '?')
        email = u.get('email', '?')
        uid = str(u.get('id', '?'))
        print(f'{name:<25} {email:<35} {uid:<10}')
except Exception as e:
    print(f'Parse error: {e}', file=sys.stderr)
    print(raw)
"
}

cmd_milestones() {
  echo "=== Milestones (for task milestone field) ==="
  # Use tasks milestones.sh list which goes through admin-api proxy
  local script_dir
  script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  if [[ -f "${script_dir}/milestones.sh" ]]; then
    bash "${script_dir}/milestones.sh" list
    return $?
  fi
  # Fallback: direct API call
  api_call GET "${API}/milestones" | python3 -c "
import sys, json
try:
    raw = sys.stdin.read()
    d = json.loads(raw)
    milestones = d if isinstance(d, list) else d.get('data', [])
    if not milestones:
        print('No milestones found.')
        sys.exit(0)
    print(f'Total: {len(milestones)} milestones\n')
    print(f'{\"Name\":<30} {\"Status\":<10} {\"Due Date\":<12} {\"ID\":<6}')
    print('-' * 60)
    for m in milestones:
        name = m.get('name', '?')[:28]
        status = m.get('status', '?')
        due = m.get('due_date', '-') or '-'
        mid = str(m.get('id', '?'))
        print(f'{name:<30} {status:<10} {due:<12} {mid:<6}')
except Exception as e:
    print(f'Parse error: {e}', file=sys.stderr)
    print(raw)
"
}

cmd_validate() {
  cat <<EOF
=== Task Required Fields ===

When creating a task, the following fields are REQUIRED:
  --title       Task title (max 200 chars)
  --priority    high | medium | low  (only these 3 values)
  --assignee    Agent slug (from 'bash members.sh agents')
  --reporter    Agent slug (from 'bash members.sh agents')
  --milestone   Milestone name (from 'bash members.sh milestones')

=== Milestone Required Fields ===

When creating a milestone:
  --title       Milestone title
  --assignee    Agent slug (from 'bash members.sh agents')
  --reporter    Human user name (from 'bash members.sh users')

=== Allowed Values ===

priority:   high, medium, low (no other values accepted)
assignee:   Must be an existing agent slug
reporter:   Task → agent slug | Milestone → human user name
watcher:    Must be an existing agent slug
milestone:  Must be an existing milestone name

=== Workflow ===

1. bash members.sh agents       # Check available agents
2. bash members.sh milestones   # Check available milestones
3. bash members.sh users        # Check available users (for milestone reporter)
4. bash tasks.sh create --title "..." --priority high --assignee <agent> --reporter <agent> --milestone <name>
EOF
}

# Main
[[ $# -lt 1 ]] && usage
CMD="$1"; shift
case "$CMD" in
  agents)     cmd_agents "$@";;
  users)      cmd_users "$@";;
  milestones) cmd_milestones "$@";;
  validate)   cmd_validate "$@";;
  help)       usage;;
  *)          echo "Unknown command: $CMD"; usage;;
esac
