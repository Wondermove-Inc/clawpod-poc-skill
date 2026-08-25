#!/usr/bin/env bash
# Tasks API wrapper — Attachment management
# Usage: bash attachments.sh <command> [options]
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
Tasks CLI — Attachment management

Commands:
  list                <task-id>                     List attachments for a task
  upload              <task-id> [options]           Upload and register a task attachment
  upload-url          <task-id> [options]           Request task presigned upload URL only
  confirm             <task-id> [options]           Confirm/register task upload in DB
  download            <task-id> <attachment-id>     Get task attachment download URL

  milestone-list      <milestone-id>                List attachments for a milestone
  milestone-upload    <milestone-id> [options]      Upload and register a milestone attachment
  milestone-upload-url <milestone-id> [options]     Request milestone presigned upload URL only
  milestone-confirm   <milestone-id> [options]      Confirm/register milestone upload in DB
  milestone-download  <milestone-id> <attachment-id> Get milestone attachment download URL

upload options:
  --file <path>             Local file to upload (required for upload / milestone-upload)
  --filename <name>         File name (defaults to basename of --file)
  --file-size <bytes>       File size in bytes (defaults to stat of --file)
  --mime-type <type>        MIME type (defaults to file-detected or application/octet-stream)

upload-url options:
  --filename <name>         File name (required)
  --file-size <bytes>       File size in bytes (required)
  --mime-type <type>        MIME type (required)

confirm options:
  --s3-key <key>            S3 key from upload response (required)
  --filename <name>         File name (required)
  --file-size <bytes>       File size in bytes (required)
  --mime-type <type>        MIME type (required)
EOF
  exit 1
}

json_set_string() {
  python3 -c "import sys,json; d=json.load(sys.stdin); d[sys.argv[1]]=sys.argv[2]; print(json.dumps(d))" "$1" "$2"
}

json_set_number() {
  python3 -c "import sys,json; d=json.load(sys.stdin); d[sys.argv[1]]=int(sys.argv[2]); print(json.dumps(d))" "$1" "$2"
}

extract_json_field() {
  python3 -c "import sys,json; d=json.load(sys.stdin); d=d.get('data', d) if isinstance(d, dict) else d; print(d[sys.argv[1]])" "$1"
}

put_file() {
  local upload_url="$1"
  local file_path="$2"
  local mime_type="$3"
  local tmpfile
  tmpfile=$(mktemp)
  local http_code
  http_code=$(curl -sS -o "$tmpfile" -w "%{http_code}" -X PUT "$upload_url" -H "Content-Type: ${mime_type}" --data-binary "@$file_path")
  if [[ "$http_code" -ge 200 && "$http_code" -lt 300 ]]; then
    rm -f "$tmpfile"
    return 0
  fi
  echo "Error: upload PUT HTTP $http_code" >&2
  cat "$tmpfile" >&2
  rm -f "$tmpfile"
  return 1
}

detect_mime() {
  local file="$1"
  file --brief --mime-type "$file" 2>/dev/null || echo "application/octet-stream"
}

parse_upload_args() {
  local json="{}"
  FILE_PATH=""
  FILENAME=""
  FILE_SIZE=""
  MIME_TYPE=""
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --file) FILE_PATH="$2"; shift 2;;
      --filename) FILENAME="$2"; shift 2;;
      --file-size) FILE_SIZE="$2"; shift 2;;
      --mime-type) MIME_TYPE="$2"; shift 2;;
      *) echo "Unknown option: $1"; usage;;
    esac
  done
  if [[ -n "$FILE_PATH" ]]; then
    [[ -f "$FILE_PATH" ]] || { echo "File not found: $FILE_PATH" >&2; exit 1; }
    [[ -n "$FILENAME" ]] || FILENAME="$(basename "$FILE_PATH")"
    [[ -n "$FILE_SIZE" ]] || FILE_SIZE="$(stat -c%s "$FILE_PATH")"
    [[ -n "$MIME_TYPE" ]] || MIME_TYPE="$(detect_mime "$FILE_PATH")"
  fi
  [[ -n "$FILENAME" ]] || { echo "--filename required" >&2; exit 1; }
  [[ -n "$FILE_SIZE" ]] || { echo "--file-size required" >&2; exit 1; }
  [[ -n "$MIME_TYPE" ]] || { echo "--mime-type required" >&2; exit 1; }
  json=$(echo "$json" | json_set_string filename "$FILENAME")
  json=$(echo "$json" | json_set_number fileSize "$FILE_SIZE")
  json=$(echo "$json" | json_set_string mimeType "$MIME_TYPE")
  echo "$json"
}

parse_confirm_args() {
  local json="{}"
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --s3-key) json=$(echo "$json" | json_set_string s3Key "$2"); shift 2;;
      --filename) json=$(echo "$json" | json_set_string filename "$2"); shift 2;;
      --file-size) json=$(echo "$json" | json_set_number fileSize "$2"); shift 2;;
      --mime-type) json=$(echo "$json" | json_set_string mimeType "$2"); shift 2;;
      *) echo "Unknown option: $1"; usage;;
    esac
  done
  echo "$json"
}

cmd_list() {
  local id="$1"
  api_call GET "${API}/tasks/${id}/attachments" | pretty
}

cmd_upload_url() {
  local id="$1"; shift
  local json
  json=$(parse_upload_args "$@")
  api_call POST "${API}/tasks/${id}/attachments/upload-url" -H "Content-Type: application/json" -d "$json" | pretty
}

cmd_confirm() {
  local id="$1"; shift
  local json
  json=$(parse_confirm_args "$@")
  api_call POST "${API}/tasks/${id}/attachments" -H "Content-Type: application/json" -d "$json" | pretty
}

cmd_upload() {
  local id="$1"; shift
  local args=("$@")
  FILE_PATH=""
  local i=0
  while [[ $i -lt ${#args[@]} ]]; do
    if [[ "${args[$i]}" == "--file" ]]; then FILE_PATH="${args[$((i+1))]}"; fi
    i=$((i+1))
  done
  [[ -n "$FILE_PATH" ]] || { echo "--file required for upload" >&2; exit 1; }
  local req upload_resp upload_url s3_key
  req=$(parse_upload_args "$@")
  upload_resp=$(api_call POST "${API}/tasks/${id}/attachments/upload-url" -H "Content-Type: application/json" -d "$req")
  upload_url=$(echo "$upload_resp" | extract_json_field uploadUrl)
  s3_key=$(echo "$upload_resp" | extract_json_field s3Key)
  local mime_type
  mime_type=$(echo "$req" | extract_json_field mimeType)
  put_file "$upload_url" "$FILE_PATH" "$mime_type"
  local confirm_json
  confirm_json=$(echo "$req" | json_set_string s3Key "$s3_key")
  api_call POST "${API}/tasks/${id}/attachments" -H "Content-Type: application/json" -d "$confirm_json" | pretty
}

cmd_download() {
  local task_id="$1"
  local att_id="$2"
  api_call GET "${API}/tasks/${task_id}/attachments/${att_id}/download" | pretty
}

cmd_milestone_list() {
  local id="$1"
  api_call GET "${API}/milestones/${id}/attachments" | pretty
}

cmd_milestone_upload_url() {
  local id="$1"; shift
  local json
  json=$(parse_upload_args "$@")
  api_call POST "${API}/milestones/${id}/attachments/upload-url" -H "Content-Type: application/json" -d "$json" | pretty
}

cmd_milestone_confirm() {
  local id="$1"; shift
  local json
  json=$(parse_confirm_args "$@")
  api_call POST "${API}/milestones/${id}/attachments" -H "Content-Type: application/json" -d "$json" | pretty
}

cmd_milestone_upload() {
  local id="$1"; shift
  local args=("$@")
  FILE_PATH=""
  local i=0
  while [[ $i -lt ${#args[@]} ]]; do
    if [[ "${args[$i]}" == "--file" ]]; then FILE_PATH="${args[$((i+1))]}"; fi
    i=$((i+1))
  done
  [[ -n "$FILE_PATH" ]] || { echo "--file required for milestone-upload" >&2; exit 1; }
  local req upload_resp upload_url s3_key confirm_json
  req=$(parse_upload_args "$@")
  upload_resp=$(api_call POST "${API}/milestones/${id}/attachments/upload-url" -H "Content-Type: application/json" -d "$req")
  upload_url=$(echo "$upload_resp" | extract_json_field uploadUrl)
  s3_key=$(echo "$upload_resp" | extract_json_field s3Key)
  local mime_type
  mime_type=$(echo "$req" | extract_json_field mimeType)
  put_file "$upload_url" "$FILE_PATH" "$mime_type"
  confirm_json=$(echo "$req" | json_set_string s3Key "$s3_key")
  api_call POST "${API}/milestones/${id}/attachments" -H "Content-Type: application/json" -d "$confirm_json" | pretty
}

cmd_milestone_download() {
  local milestone_id="$1"
  local att_id="$2"
  api_call GET "${API}/milestones/${milestone_id}/attachments/${att_id}/download" | pretty
}

[[ $# -lt 1 ]] && usage
CMD="$1"; shift
case "$CMD" in
  list)                  cmd_list "$@";;
  upload)                cmd_upload "$@";;
  upload-url)            cmd_upload_url "$@";;
  confirm)               cmd_confirm "$@";;
  download)              cmd_download "$@";;
  milestone-list)        cmd_milestone_list "$@";;
  milestone-upload)      cmd_milestone_upload "$@";;
  milestone-upload-url)  cmd_milestone_upload_url "$@";;
  milestone-confirm)     cmd_milestone_confirm "$@";;
  milestone-download)    cmd_milestone_download "$@";;
  help)                  usage;;
  *)                     echo "Unknown command: $CMD"; usage;;
esac
