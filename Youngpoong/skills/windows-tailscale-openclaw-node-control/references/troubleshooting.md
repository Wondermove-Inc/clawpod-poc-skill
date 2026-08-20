# Windows OpenClaw Node Troubleshooting

Do not include real hostnames, IPs, usernames, node IDs, request IDs, hashes, tokens, or keys in durable troubleshooting notes. Use placeholders.

## Agent cannot find Windows PC

Likely causes:
- Windows Tailscale is disconnected;
- Agent/Gateway host is in a different tailnet;
- Windows PC is asleep or offline;
- wrong Tailscale IP or MagicDNS name;
- ACL or tailnet policy blocks reachability.

User checks:
- Windows Tailscale shows Connected.
- Windows PC is awake.
- Agent and Windows PC are expected to be in the same tailnet.

## SSH permission denied

Likely causes:
- wrong Windows SSH username;
- Microsoft/local/domain username format mismatch;
- public key not registered;
- `authorized_keys.txt` accidental filename;
- key file has BOM/CRLF corruption;
- account is in Administrators group but `C:\ProgramData\ssh\administrators_authorized_keys` is missing;
- ACL is too open or incorrect;
- `sshd` was not restarted.

Recovery:
- verify username with user or local Windows account listing;
- verify `hostname` and `whoami` when any login succeeds;
- rewrite key file as ASCII/UTF-8 without BOM;
- normalize line endings;
- use Administrator key path when applicable;
- set ACL with Administrator/SYSTEM and restart `sshd`;
- never request or print Windows passwords.

## Gateway port unreachable

Likely causes:
- wrong Gateway Tailscale IP or host;
- Gateway not listening on expected port;
- Gateway bind excludes Tailscale interface;
- firewall blocks traffic;
- not same tailnet.

User-runnable probe:

```powershell
Test-NetConnection -ComputerName <GATEWAY_TAILSCALE_IP_OR_HOST> -Port <GATEWAY_PORT>
```

Do not proceed to node pairing until this succeeds.

## Protocol or version mismatch

Gateway and Windows OpenClaw versions differ.

Recovery:
- check both versions;
- install matching Windows OpenClaw version;
- restart node process after update;
- re-check pairing and capabilities.

## Pairing required or stale request

Facts:
- `openclaw node run/install` connects to the Gateway.
- WebSocket nodes use device pairing.
- Current request IDs can change after retries.

Recovery:
- re-list current pending requests immediately before approval;
- approve only the exact current request that matches expected target;
- then verify device and node pairing separately when both apply.

## Node paired but disconnected or commands unavailable

Likely causes:
- Windows PC offline or sleeping;
- Tailscale disconnected;
- node service/task stopped;
- version/token mismatch;
- duplicate or stale node record;
- device pairing complete but node pairing still pending;
- requested `tools.exec` policy closed;
- node-host approvals block command execution.

Recovery:
- verify Tailscale and Gateway reachability;
- verify Windows node process exists;
- verify process owner and SessionId;
- verify TCP connection to Gateway;
- verify caps include needed tools;
- verify both exec approval layers.

## Node in wrong Windows session

Symptoms:
- node connected but GUI automation cannot see target app;
- screenshots show lock screen or wrong desktop;
- MCP transport works but app is invisible.

Recovery:
- detect active interactive SessionId;
- detect active user;
- detect node process owner and SessionId;
- run node through supported service first;
- use Scheduled Task Interactive only with exact approval;
- verify process SessionId equals active interactive SessionId before GUI work.

Never hard-code a SessionId.

## MCP transport works but app control fails

Likely causes:
- MCP server runs as different Windows user;
- MCP server runs in a non-interactive/session 0 context;
- target app runs elevated and MCP server does not;
- target app scripting API is disabled;
- desktop is locked;
- app is not running or is in another session.

Recovery:
- verify MCP gates separately;
- verify process owner and SessionId for MCP server and app;
- perform read-only app visibility probe;
- enable app scripting only with exact approval where required.

## Exec policy still asks for approval

Likely causes:
- only local `openclaw exec-policy` was changed;
- node-host approvals were not changed;
- wrong target node;
- stale approval file;
- requested `tools.exec` and node-host approvals are not both open.

Recovery:
- read `references/exec-policy-full-off.md`;
- verify requested policy;
- verify node-host `~/.openclaw/exec-approvals.json`;
- apply node changes only with exact approval using `openclaw approvals set --node`;
- run normal Windows `system.run` wrapper probes.

Note: explicit nested `cmd.exe /c` can hit safe binder limits while the normal wrapper succeeds.

## GUI click wrong target

Likely causes:
- multiple browser windows or tabs;
- foreground console covers target;
- screen locked;
- SSH session differs from active desktop session;
- target UI not visible;
- DPI/scaling or window focus changed.

Recovery:
- isolate one browser window/profile;
- capture before clicking;
- verify target text/menu;
- click one step;
- capture after clicking;
- stop on unknown dialogs.

## Korean text mojibake

Use Unicode clipboard methods instead of direct typed literals.

## Unknown modal, UAC, login, CAPTCHA, payment, or permission dialog

Stop and ask the user. Do not click through.
