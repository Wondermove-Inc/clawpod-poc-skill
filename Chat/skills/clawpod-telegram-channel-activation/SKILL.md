---
name: "clawpod-telegram-channel-activation"
description: "WHEN setting up or debugging OpenClaw Telegram. CAN guide SecretRef config, access, delivery, and validation. BOUNDARY: use Telegram APIs for live actions."
---

# ClawPoD Telegram Channel Activation

Use this skill for the native OpenClaw Telegram Bot API integration. The canonical config target is `channels.telegram`, not a skill or plugin entry.

## Safety and approval boundaries

Never expose bot tokens, webhook secrets, Telegram user/chat IDs, private endpoints, or credential-bearing config. Use protected secret storage and SecretRef objects only, never plaintext or token files. Do not place secrets in chat, prompts, memory Markdown, Workboard, logs, screenshots, reports, or examples.

Stop for explicit approval before config writes, secret-provider changes, Gateway reload/restart, BotFather setting changes, webhook/public ingress changes, pairing approval, allowlist or group-access expansion, live sends, or destructive actions. Keep groups disabled by default. Do not call Telegram APIs or perform live message actions under this skill; route those actions through the Telegram-capable messaging/API surface after target and content approval.

## Workflow

1. Read `references/onboarding.md` before activation or config repair.
2. Inspect the live schema first with Gateway `config.schema.lookup` for `channels.telegram`, each field to be changed, and `secrets`; treat the live schema as authoritative over examples.
3. Read effective config through a redacting interface. Record only presence, type, policy, and health, never resolved secret values.
4. Choose Long Polling unless a webhook is explicitly required and its public ingress, TLS, reverse proxy, bind address, URL, and secret are approved.
5. Design fail-closed access: `dmPolicy: "pairing"` or explicit numeric allowlist, `groupPolicy: "disabled"`, and no `groups` entries initially.
6. Define an env, file, or exec provider under `secrets.providers`, then set `channels.telegram.botToken` to `{ source, provider, id }`. Use a separate SecretRef for `webhookSecret` when webhook mode is approved.
7. Back up the current config with restrictive permissions and prepare an exact rollback before writing. Validate the candidate config and active SecretRefs before applying it.
8. After approval, apply the smallest patch. Reload/restart only when required and approved.
9. Verify bounded health first: Gateway health, channel status/probe, redacted diagnostics, and relevant logs. Stop and roll back on schema, secret-resolution, auth, or startup failure.
10. Run one approved DM test only after health passes. Pairing approval is a separate gate. Do not test groups until separately approved and explicitly configured.
11. Record redacted evidence, rollback result/readiness, and remaining risks.

## Pairing and allowlists

Pairing codes expire after one hour and unknown senders are not processed before approval. Use `openclaw pairing list telegram` and approve only a code the user confirms. Pairing grants DM access only; it never authorizes group senders. For durable one-owner access, prefer `dmPolicy: "allowlist"` with explicit numeric Telegram user IDs after identity verification. Never use usernames as durable authorization.

## References

- Read `references/onboarding.md` for BotFather, transport selection, SecretRefs, backup, apply, and validation gates.
- Read `references/telegram-message-delivery.md` before any delivery test or outbound design.
- Read `references/troubleshooting.md` when startup, auth, polling, webhook, command, or visibility checks fail.

These references provide procedure, not authorization for writes, restarts, pairing approval, BotFather changes, public ingress, or live messages.
