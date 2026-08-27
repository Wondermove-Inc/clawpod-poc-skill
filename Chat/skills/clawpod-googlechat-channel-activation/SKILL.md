---
name: "clawpod-googlechat-channel-activation"
description: "WHEN activating/debugging OpenClaw Google Chat, not Slack/Telegram/WhatsApp or Workspace admin. CAN guide HTTP setup. BOUNDARY: live actions use channel APIs."
---

# ClawPoD Google Chat Channel Activation

Use this skill only for OpenClaw's native Google Chat channel at `channels.googlechat`. It supports DMs and Spaces through an HTTP webhook only. Do not claim polling or WebSocket support. Route Slack, Telegram, WhatsApp, generic Google Workspace administration, and one-off live Chat sends/uploads/reactions to their matching capability or channel API.

## Safety and approval boundaries

Treat service-account JSON, SecretRef resolution, bearer/system ID tokens, app principals, user/space IDs, webhook hosts, project numbers, pairing codes, message bodies, and private logs as sensitive. Never place live values in chat, prompts, memory Markdown, Workboard, screenshots, reports, examples, or proposal artifacts. Use placeholders and redacted presence/type/health evidence.

Stop for explicit approval before creating or changing a Google Cloud project, API, service account/key, Chat app, visibility, status, triggers, public ingress, DNS/TLS, config, SecretRefs, pairing/allowlists, Space policy, Gateway restart/reload, live messages, uploads, reactions, or destructive recovery. Capture credentials only through protected secret storage. Do not inspect, echo, or convert service-account JSON into plaintext config.

Keep public exposure path-limited to the one exact configured webhook path, not a prefix wildcard. Keep the dashboard and every other Gateway route private. Treat Funnel, reverse-proxy, firewall, and immutable-image rollout changes as separate infrastructure approvals.

## Workflow

1. Read [references/onboarding.md](references/onboarding.md) before activation or config repair.
2. Inspect the active `channels.googlechat` schema and every field to be changed; treat it as authoritative over examples.
3. Read effective config only through redacting tooling. Confirm plugin state, Gateway health, effective webhook path, selected audience branch, credential-ref presence, and access policies without exposing values.
4. Choose exactly one audience branch: `app-url` with the exact HTTPS webhook URL, or `project-number` with the Cloud project number. Do not mix them.
5. Use `serviceAccountRef` or a SecretRef-valued `serviceAccount`; use `serviceAccountFile` only when an approved, host-protected file is required. Avoid inline JSON.
6. Design fail-closed access: DM `pairing`, `groupPolicy: "disabled"`, `configWrites: false`, `allowBots: false`, and `dangerouslyAllowNameMatching: false`. Add Spaces only after separate approval, with stable `users/...` and `spaces/...` IDs and mention gating.
7. Back up redacted/config state safely, prepare rollback, validate the full candidate and active SecretRefs, then obtain approval for the exact patch and any restart.
8. Apply the smallest change. Verify with method-aware probes before a live Chat event: unrelated path 404, GET webhook 405, malformed or empty JSON POST 400. A validly shaped unsigned POST should remain unauthorized; never replay real payloads or tokens.
9. Run bounded status/probe and privacy-safe logs. Then perform one approved DM event, approve only a fresh user-confirmed pairing request, and verify a fresh event. If the allowlist write is durable but the running channel still challenges the same verified sender, treat stale in-memory state as a hypothesis and restart only with approval.
10. Read [references/troubleshooting.md](references/troubleshooting.md) for 401, repeated pairing, mention, or Funnel failures, and [references/message-delivery.md](references/message-delivery.md) before delivery/thread tests.

## Access and routing

Use immutable resource IDs. Direct targets are `users/<id>` and Spaces are `spaces/<id>`. Raw email matching is mutable and requires the break-glass `dangerouslyAllowNameMatching`; do not enable it by default. DM pairing grants DM access only, never Space authorization.

Inbound agent selection is deterministic through bindings. Session storage is separate: Google Chat DMs follow global `session.dmScope` (default `main`), while Spaces use isolated group sessions. For multiple DM senders, choose an appropriate per-peer DM scope and restrict the selected agent's tools. Do not use session keys as authorization.

## Source of truth

Re-check the installed `docs/channels/googlechat.md`, `pairing.md`, `channel-routing.md`, Gateway secrets/security docs, active schema, Google Chat config types, and installed verifier/webhook/delivery bundles after an OpenClaw upgrade. The references provide procedure, not authorization for external or runtime changes.
