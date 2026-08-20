# MCP Verification For Windows Interactive Apps

MCP verification has separate gates. Transport success is not application control success.

Use this file when validating an MCP server that should control or inspect an app on a Windows OpenClaw node.

## Required Gates

### Gate 1: HTTP Transport

Verify:
- MCP endpoint is reachable over the expected host and port.
- HTTP/WebSocket transport responds.
- No credential, token, or secret is printed.

Evidence:
- status code or connection result;
- safe server name/version if exposed.

This proves only transport.

### Gate 2: Schema And Tool Enumeration

Verify:
- MCP schema can be fetched.
- Tool list can be enumerated.
- Expected read-only tools are present.

Evidence:
- safe list of tool names;
- no argument values containing secrets.

This proves server/tool registration.

### Gate 3: Read-Only Tool Call

Run a harmless read-only call, for example:
- server status;
- list windows;
- list sessions;
- get app version;
- read-only health probe.

Evidence:
- call succeeds;
- response is concise and safe;
- no private document or screen content is exposed unless explicitly approved.

This proves tool invocation.

### Gate 4: Application Session Visibility

Verify the MCP server can see or control the target app in the same Windows user and active interactive desktop session.

Check:
- MCP server process owner;
- MCP server process SessionId;
- target app process owner;
- target app process SessionId;
- active logged-in desktop SessionId;
- target app scripting/automation prerequisites;
- elevation boundary, locked desktop, or remote session mismatch.

Evidence:
- same user/session confirmed;
- app visible through a read-only app-specific call;
- app-control prerequisite enabled.

This proves app-context access.

## Generic App Prerequisites

Confirm:
- target application is installed;
- target application is running or launchable;
- target app is in the interactive session, not only a service/session 0 context;
- target app is not elevated while MCP server is non-elevated, unless explicitly intended and approved;
- app scripting or automation API is enabled if required;
- app state is safe for read-only probes.

## SAP GUI Example

For SAP GUI MCP or scripting validation, keep the checks read-only until the user approves mutations.

Verify:
- SAP GUI is installed for the same Windows user;
- SAP Logon or SAP GUI process runs in the active interactive SessionId;
- SAP GUI Scripting is enabled on the client and server side when required;
- scripting warning/prompt behavior is understood;
- the MCP server or helper runs as the same Windows user/session;
- a read-only session/window enumeration succeeds;
- no transaction execution, data changes, approvals, exports, or submissions occur without exact approval.

Possible read-only evidence:
- SAP GUI process exists;
- scripting engine is available;
- connection/session count is visible;
- active window title or safe metadata is visible.

Do not treat HTTP endpoint success as SAP GUI control success.
