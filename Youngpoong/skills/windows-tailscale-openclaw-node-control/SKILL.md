---
name: "windows-tailscale-openclaw-node-control"
description: "Windows node onboarding via Tailscale, SSH, GUI session, MCP, and required full/off."
---

# Windows Tailscale OpenClaw Node Control Skill

Use this skill to connect a fresh Windows 10/11 PC to an OpenClaw Gateway as a controllable node over Tailscale, OpenSSH, and OpenClaw Node, then verify command, GUI, MCP, and persistent execution readiness.

Prefer programmatic control before screen control. Verify every gate before moving to the next gate.

## Safety Boundaries

Never expose or persist plaintext secrets, tokens, passwords, SSH private keys, Tailscale auth keys, Gateway shared tokens, raw environment variables, private config, host-specific hashes, or secret-bearing logs.

Never embed real hostnames, IPs, usernames, node IDs, device IDs, request IDs, task names, tokens, keys, hashes, or user-specific identifiers in skill artifacts, examples, or reports. Use placeholders.

Read-only discovery does not need approval. Mutating steps need exact user approval for the exact target and exact action, including:
- OpenSSH installation or service changes;
- firewall changes;
- key installation or ACL changes;
- OpenClaw installation, service, task, or autostart changes;
- pairing approvals;
- node-host approval changes;
- permanent `security=full, ask=off, askFallback=full` execution policy changes;
- any destructive, production-impacting, credential, financial, legal, external, or irreversible action.

Do not teach bypassing approvals. If exact approval is absent, block before the mutating step.

Stop and ask on unknown UAC prompts, login/payment/permission dialogs, CAPTCHA/human-verification, unfamiliar modals, or failed-gate risk acceptance.

## Source Of Truth And References

Use the current user request as the source of truth for target PC, scope, and approval.

Read supporting references when needed:
- `references/verified-workflow.md` for phase gates and evidence.
- `references/windows-powershell-snippets.md` for user-runnable Windows snippets.
- `references/user-facing-manual.md` for user-facing setup instructions.
- `references/troubleshooting.md` for recovery.
- `references/mcp-verification.md` for MCP gates.
- `references/exec-policy-full-off.md` for required permanent exec policy procedure.

For a read-only Windows diagnostic script, use `scripts/verify-windows-node.ps1`.

Use this quick map for progressive disclosure:

| Situation | Read |
|---|---|
| End-to-end onboarding and evidence gates | `references/verified-workflow.md` |
| SSH, pairing, session, or command failure | `references/troubleshooting.md` |
| MCP transport or application visibility | `references/mcp-verification.md` |
| Required permanent exec policy | `references/exec-policy-full-off.md` |
| Human-run Windows setup commands | `references/windows-powershell-snippets.md` |

## User-Facing Documentation Rule

For end-user setup instructions, show only:
1. commands the human must run on the Windows PC;
2. prompts the human must type in OpenClaw chat.

Do not expose Gateway host shell commands, internal agent workspace commands, or secret-handling internals unless the user explicitly asks for an operator runbook.

## Phase 0: Intake And Approval Boundary

Confirm:
- target Windows PC identity placeholder, not embedded in docs;
- expected control goal;
- whether GUI control, MCP control, or command execution is required;
- whether permanent node exec policy `security=full, ask=off, askFallback=full` is in scope;
- which mutating steps the user has explicitly approved.

If full setup is requested, explain that setup has read-only gates and separate mutating approval gates.

## Phase 1: Tailscale And Agent Host Readiness

Verify the Agent/Gateway side is in the same Tailscale tailnet before attempting Windows SSH.

Safe readiness indicators:
- Tailscale backend is running;
- Agent/Gateway host has a Tailscale IP;
- target Windows peer is visible or reachable when expected;
- no blocking health warning;
- tailnet route is private and expected.

Do not print auth keys, state files, tokens, or raw secret-bearing config.

If login is needed:
1. obtain or generate the approved Tailscale login path;
2. deliver only the login URL or user-safe action;
3. wait for user confirmation;
4. re-check readiness.

## Phase 2: Windows Identity And SSH Readiness

Collect or verify:
- Windows Tailscale IP or MagicDNS name;
- Windows SSH username;
- account kind, local, Microsoft, or domain;
- `hostname` proof;
- `whoami` proof.

Default to key-based SSH. Protect temporary keys:
- create private keys with owner-only permissions;
- store private keys only in approved secret handling or a protected temp path;
- share only the `.pub` line;
- delete temporary files when no longer needed;
- never paste private key material into chat, files, prompts, or logs.

Verify SSH with:
- strict target host;
- explicit username;
- `hostname`;
- `whoami`;
- a simple shell probe.

Recover common SSH issues:
- username mismatch, including Microsoft account or domain format;
- CRLF/BOM corruption in `authorized_keys`;
- accidental `authorized_keys.txt`;
- Administrator accounts needing `C:\ProgramData\ssh\administrators_authorized_keys`;
- incorrect ACLs;
- `sshd` not restarted after key changes.

## Phase 3: Gateway Reachability From Windows

Before node setup, verify Windows can reach the Gateway endpoint.

For manual user verification, use:

```powershell
Test-NetConnection -ComputerName <GATEWAY_TAILSCALE_IP_OR_HOST> -Port <GATEWAY_PORT>
```

Required success:

```text
TcpTestSucceeded : True
```

If this fails, stop node setup and diagnose Tailscale, Gateway bind, port, firewall, or tailnet mismatch.

## Phase 4: OpenClaw Version Match And Safe Bootstrap

Gateway and Windows OpenClaw versions must match before relying on node behavior.

Verify:
- Gateway OpenClaw version;
- Windows OpenClaw version;
- Node.js/npm readiness if installing from npm;
- package path and command path.

Bootstrap device auth safely:
- do not persist the Gateway shared token in shell history, profile files, task definitions, service definitions, logs, or docs;
- inject the token only for immediate process use when required;
- prefer supported OpenClaw install/run mechanisms;
- scrub temporary token-bearing files and command traces where practical.

Important facts:
- `openclaw node run` and `openclaw node install` connect to the Gateway.
- WebSocket nodes use device pairing.
- Current request IDs can change after retries or auth changes.
- Re-list pending pairing requests immediately before approval.
- Approve only the current exact request for the expected device/node identity.

## Phase 5: Pairing Gates

Treat device pairing and node pairing as separate gates when both exist.

Before approval:
- re-list current pending requests;
- match expected PC identity without exposing user-specific values in durable docs;
- confirm request type, role, and target;
- ask for exact approval if approval has not already been granted for this exact current request.

After approval, verify:
- device is trusted;
- node is paired;
- node is connected;
- expected capabilities appear, including browser/system when required;
- `system.run` and `system.which` are available if command execution is needed.

Do not approve stale, ambiguous, or mismatched requests.

## Phase 6: Persistent Interactive Desktop Execution

Node connected does not prove GUI readiness.

The node process used for GUI automation must run in the actual active logged-in interactive Windows desktop session. Never hard-code a SessionId. Detect it.

Use supported OpenClaw service or install mechanism first. Use a Scheduled Task with interactive logon only as an explicitly approved fallback when the supported service cannot satisfy GUI/session requirements.

Verify:
- active interactive session ID;
- logged-in user for that session;
- node process owner;
- node process SessionId;
- TCP connection from node process to Gateway;

Useful read-only Windows probes include `quser`, `Get-Process`, `Get-CimInstance Win32_Process`, and `Get-NetTCPConnection`. Use the bundled diagnostic script when available; it redacts host/user identifiers by default.

Then verify:
- node paired and connected;
- node capabilities;
- successful `system.run` and `system.which`;
- screenshot or app visibility when GUI work is required.

If the node runs in the wrong session, do not proceed with GUI work. Reconfigure the supported service or ask for approval for an interactive Scheduled Task fallback.

## Phase 7: Windows Node Execution Permissions

For this user's deployment workflow, permanent node exec policy `security=full, ask=off, askFallback=full` is a required completion step, not optional.

Still require explicit per-target user approval before applying it because it grants broad execution.

Facts:
- `openclaw exec-policy` is local-only and does not push node approvals.
- Node host approvals are enforced on the node host in `~/.openclaw/exec-approvals.json`.
- Node changes use `openclaw approvals set --node`.
- Effective approval-free execution requires both layers open:
  - requested `tools.exec` policy;
  - node-host approvals.

Before applying:
- read `references/exec-policy-full-off.md`;
- identify exact target node;
- back up the existing node-host approval file;
- record a hash of the backup without exposing user-specific values;
- prepare dry-run/diff;
- show exact intended target and change;
- obtain exact approval;
- keep rollback instructions ready.

After applying:
- verify requested `tools.exec` policy;
- verify node-host approvals;
- run approval-free normal Windows shell probes through the normal Windows `system.run` wrapper, such as echo, `whoami`, and Python version if Python is expected.

Note: explicit nested `cmd.exe /c` invocations can hit safe binder limits even when the normal Windows `system.run` wrapper succeeds. This is an invocation-shape binding limitation: OpenClaw may refuse a command whose concrete executable/script operands cannot be safely bound, even though the effective exec policy is open. Prefer normal wrapper probes for final approval-free verification unless testing nested shell behavior specifically.

## Phase 8: GUI Readiness

Before GUI automation, verify:
- Windows has an active logged-in desktop session;
- screen is unlocked or task supports locked execution;
- target app is installed;
- target app is visible in the same interactive user session;
- no console or prompt covers the target UI;
- browser windows/tabs are isolated if browser work is requested;
- no login/CAPTCHA/payment/unknown permission prompt blocks progress.

For Korean or other non-ASCII text input, prefer Unicode clipboard methods over raw keystroke literals.

Use observe → act → verify → recover. Do not chain risky GUI actions without verification.

## Phase 9: MCP Verification

Verify MCP in separate gates. Do not report transport success as app-control success.

Required MCP gates:
1. HTTP transport reachable.
2. Schema/tool enumeration succeeds.
3. A read-only tool call succeeds.
4. Target application visibility/control succeeds in the same Windows user and interactive session.

Also verify application prerequisites:
- target app is running or launchable;
- app scripting/automation API is enabled when required;
- MCP server runs as the same Windows user or can access the same session/app context;
- locked desktop, elevated app boundaries, or wrong SessionId are not blocking visibility.

For concrete examples, including SAP GUI, read `references/mcp-verification.md`.

## Phase 10: Evidence And Reporting

Report concise evidence:
- phase status, done/in progress/blocked;
- approved scope and exact approval boundary;
- target placeholders, not real identifiers in durable docs;
- Tailscale readiness;
- SSH hostname/whoami proof;
- Gateway reachability;
- OpenClaw version match;
- pairing status;
- node capabilities and command probes;
- active session and process SessionId proof;
- MCP gates separately, if used;
- exec policy proof, if in deployment scope;
- blockers and next owner.

Do not include raw screenshots, clipboard contents, private UI text, secret-bearing configs, raw environment output, token values, or private host identifiers unless explicitly requested and safe.

## Recovery

Read `references/troubleshooting.md` for symptom-specific recovery.

Common blockers:
- Tailscale login missing or wrong tailnet.
- SSH username mismatch.
- OpenSSH key file BOM/CRLF or wrong ACL.
- Administrator account uses `administrators_authorized_keys`.
- Gateway port unreachable.
- Windows and Gateway OpenClaw versions differ.
- Pairing request is stale or mismatched.
- Node paired but disconnected.
- Node lacks `system.run` or `system.which`.
- Node process is in the wrong SessionId.
- MCP transport works but app visibility fails.
- Requested exec policy is open but node-host approvals still block commands.
- Normal wrapper succeeds while explicit nested `cmd.exe /c` hits binder limits.
- GUI is locked, covered, elevated, or in another user's session.

## Completion Checklist

Complete only when applicable gates are verified:

- [ ] Scope and approval boundary recorded.
- [ ] Tailscale same-tailnet readiness verified.
- [ ] Windows target identity verified with hostname and whoami.
- [ ] SSH key handling protected and key-based login verified.
- [ ] Username mismatch, BOM/CRLF, and Administrator key path considered.
- [ ] Windows can reach Gateway endpoint.
- [ ] Gateway and Windows OpenClaw versions match.
- [ ] Gateway shared token was not persisted.
- [ ] Current exact device/node pairing requests were re-listed before approval.
- [ ] Device/node pairing verified for the exact target.
- [ ] Node connected with expected capabilities.
- [ ] `system.run` and `system.which` verified when command execution is required.
- [ ] Node runs persistently in the detected active interactive Windows session when GUI work is required.
- [ ] Process owner, process SessionId, TCP connection, and app visibility verified.
- [ ] MCP gates verified separately when MCP is in scope.
- [ ] Permanent `security=full, ask=off, askFallback=full` exec policy completed for this user's deployment workflow, or blocked with missing exact approval.
- [ ] Both requested `tools.exec` policy and node-host approvals verified.
- [ ] Approval-free normal Windows shell probe succeeded after policy change.
- [ ] Recovery notes recorded for any blocker.
