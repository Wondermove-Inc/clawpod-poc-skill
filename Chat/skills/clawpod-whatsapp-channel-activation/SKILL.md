---
name: "clawpod-whatsapp-channel-activation"
description: "WHEN linking or debugging OpenClaw WhatsApp. CAN guide access, recovery, and validation. BOUNDARY: live sends use channel APIs; Slack/Telegram use their skills."
---

# ClawPoD WhatsApp Channel Activation

Use this skill for OpenClaw's native WhatsApp Web channel, implemented with Baileys and owned by the Gateway. The canonical config target is `channels.whatsapp`; this is not a Twilio channel. Do not use this skill for Telegram or Slack activation. A one-off live WhatsApp send belongs to the WhatsApp-capable channel tool/API, not this activation workflow.

## Safety and approval boundaries

Treat every QR image/string/data URL, linked-session credential, auth/session file, pairing store, phone number, chat or group identifier, private message, and credential path as sensitive. Never place them in chat, prompts, memory Markdown, Workboard, logs, screenshots, reports, examples, or proposal artifacts. Show a QR only on the approved trusted display, never upload or forward it, and delete every generated QR file or screenshot immediately after successful linking, cancellation, or expiry.

Stop for explicit approval before installing or enabling a plugin, writing config, linking or logging out an account, accessing an account or private history, displaying or regenerating a QR, approving a DM pairing, changing an allowlist or group policy, reloading/restarting the Gateway, sending a live message, or deleting/rotating auth state. Route live WhatsApp actions through the WhatsApp-capable messaging/API surface after exact target, account, and content approval.

Prefer a dedicated WhatsApp number. Personal-number use is supported only after the user accepts self-chat and privacy tradeoffs; enable `selfChatMode` and allow only the verified linked self number. Keep groups disabled, `configWrites: false`, and read receipts off during initial validation unless an approved requirement says otherwise.

## Workflow

1. Read `references/onboarding.md` before activation, relinking, or config repair.
2. Confirm plugin readiness, Node runtime, active Gateway health, desired account, and dedicated-versus-personal-number choice.
3. Inspect the live schema first with Gateway `config.schema.lookup` for `channels.whatsapp` and every field to be changed. Treat the active schema as authoritative over examples.
4. Read effective config only through a redacting interface. Record presence, type, policy, plugin state, link state, and health, never sensitive values.
5. Design fail-closed access: DM pairing or an explicit E.164 allowlist, `groupPolicy: "disabled"`, no group entries, `configWrites: false`, and a suitable `session.dmScope` when more than one sender may be authorized.
6. Back up current config and WhatsApp credential state with restrictive permissions, without opening, copying into reports, or resolving credential contents. Prepare an exact rollback before writes.
7. After approval, install/enable the trusted WhatsApp plugin if needed, then apply the smallest schema-valid config patch. Reload/restart only when required and approved.
8. Link through the trusted onboarding/channel login flow. If a standalone CLI cannot load the plugin because unrelated active SecretRefs are unresolved, do not weaken or replace them; use the already-running Gateway's `web.login.start` and `web.login.wait` RPC flow on a trusted surface. Handle its QR response as a secret.
9. Verify Gateway health, plugin/channel status, linked/connected listener state, and bounded logs. Then run one approved self-chat or owner DM test. Pairing approval is a separate gate.
10. Read `references/whatsapp-message-delivery.md` before delivery design or testing, and `references/troubleshooting.md` for failures. Record only redacted evidence and rollback readiness.

## Access model

`dmPolicy` supports `pairing`, `allowlist`, `open`, and `disabled`; never use `open` or `allowFrom: ["*"]` without explicit risk acceptance. Pairing requests expire after one hour and authorize DMs only. For durable owner-only access, use verified E.164 numbers. Group access is separate: DM approval does not authorize group senders, and mention/reply gating does not bypass sender authorization.

For personal-number mode, set `selfChatMode: true` and include only the verified linked self number in `allowFrom`. Use `dmPolicy: "allowlist"` for strict self-only access; use `pairing` only when separately approved additional DM senders must be onboarded. Self-chat turns skip read receipts and use self-chat safeguards. Do not infer, print, or record the number from raw auth/session files.

## References

- Read `references/onboarding.md` for plugin readiness, schema-first config, number choice, backup, QR linking, rollback, and validation gates.
- Read `references/whatsapp-message-delivery.md` before any self-chat test, outbound send, media, reaction, poll, group, or multi-account design.
- Read `references/troubleshooting.md` for plugin loading, unresolved SecretRefs, QR expiry, link health, listener, reconnect, pairing, or group failures.

These procedures do not authorize writes, plugin changes, QR display, linking/logout, restarts, pairing approval, account access, allowlist/group changes, or live messages.
