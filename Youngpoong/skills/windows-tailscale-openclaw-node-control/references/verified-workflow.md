# Verified Windows Node Workflow

Use this as the phase workflow and evidence gate checklist for a fresh Windows PC.

Do not store real hostnames, IPs, usernames, node IDs, request IDs, hashes, tokens, keys, or user-specific identifiers in this file or copied reports. Use placeholders.

## Approval Model

Read-only discovery is allowed without approval.

Exact user approval is required before:
- installing or changing OpenSSH;
- opening firewall ports;
- writing SSH keys or ACLs;
- installing or changing OpenClaw services/tasks;
- approving pairing requests;
- changing node-host approvals;
- applying permanent `security=full, ask=off, askFallback=full`;
- running destructive, external, production, credential, financial, legal, or irreversible actions.

If exact approval is missing, stop at the approval gate.

## Phase Gates

### Gate 1: Tailscale Reachability

Evidence:
- Agent/Gateway host has Tailscale connectivity.
- Windows target is reachable by Tailscale IP or MagicDNS.
- No blocking Tailscale health issue.

Do not expose auth keys or Tailscale state files.

### Gate 2: SSH Identity

Evidence:
- SSH target username is confirmed.
- `hostname` returns expected PC identity.
- `whoami` returns expected Windows account.
- Key-based SSH works without password in chat.

Recovery checks:
- username format;
- Microsoft/domain/local account mismatch;
- CRLF/BOM in key files;
- Administrator account key location;
- ACL and `sshd` restart.

### Gate 3: Gateway Reachability From Windows

Evidence:
- Windows can reach `<GATEWAY_HOST>:<GATEWAY_PORT>`.
- `TcpTestSucceeded : True`.

Do not proceed to node setup if this fails.

### Gate 4: Version And Bootstrap

Evidence:
- Gateway OpenClaw version known.
- Windows OpenClaw version matches.
- Gateway shared token, if needed, is injected only for immediate use and not persisted.

### Gate 5: Pairing

Evidence:
- Current pending requests re-listed immediately before approval.
- Request identity matches expected target.
- Device pairing approved only for the current exact request.
- Node pairing approved only for the current exact request when required.
- Node becomes paired and connected.

### Gate 6: Capability And Commands

Evidence:
- Node status connected.
- Required caps present.
- `system.which` works.
- `system.run` works for a safe read-only command.

### Gate 7: Persistent Interactive Session

Evidence:
- Active interactive SessionId detected, never assumed.
- Active session user detected.
- Node process owner detected.
- Node process SessionId equals active interactive SessionId for GUI work.
- Node process has TCP connection to Gateway.
- GUI app or screenshot visibility works when required.

Use supported service first. Use Scheduled Task Interactive only as an exact-approved fallback.

### Gate 8: MCP

Evidence gates are separate:
1. HTTP transport works.
2. Schema/tool enumeration works.
3. Read-only tool call works.
4. App-session visibility/control works.

Do not report gate 1 as app-control success.

### Gate 9: Permanent Exec Policy

Required for this user's deployment workflow as `security=full, ask=off, askFallback=full`.

Evidence:
- exact target identified;
- backup made;
- backup hash recorded safely;
- dry-run/diff reviewed;
- exact approval obtained;
- `tools.exec` requested policy verified;
- node-host approvals verified;
- approval-free normal Windows shell probes pass;
- rollback path documented.

## Final Report Template

```text
Status: done | blocked | partial

Verified:
- Tailscale:
- SSH identity:
- Gateway reachability:
- Version match:
- Pairing:
- Node capabilities:
- Interactive session:
- MCP gates:
- Exec policy security=full, ask=off, askFallback=full:

Approvals used:
- <exact approved action summary>

Blocked:
- <blocker, owner, needed input>

Next:
- <next safe action>
```
