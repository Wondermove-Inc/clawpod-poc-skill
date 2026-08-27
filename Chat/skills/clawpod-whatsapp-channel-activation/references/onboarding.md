# WhatsApp onboarding

## Establish the boundary

Confirm the account owner, Gateway host, target account id, whether the number is dedicated or personal, required DM users, and whether groups are needed. Recommend a dedicated number because it separates identity, routing, and allowlists. If the user chooses a personal number, explain that the Gateway links their WhatsApp Web session and can receive/send through that identity; require approval for `selfChatMode` and a self-only allowlist.

WhatsApp support is production-ready through WhatsApp Web using Baileys. The Gateway owns the socket, linked session, and reconnect loop. Use Node, not Bun, for stable channel operation.

## Plugin and schema preflight

Before changing state:

1. Check the active Gateway and `channels.status` for WhatsApp plugin/channel readiness.
2. If absent, use supported onboarding, `channels add`, or trusted `@openclaw/whatsapp` installation only after approval.
3. Call Gateway `config.schema.lookup` for `channels.whatsapp` and every proposed field, including `enabled`, `dmPolicy`, `allowFrom`, `selfChatMode`, `groupPolicy`, `configWrites`, `sendReadReceipts`, and account overrides.
4. Read config through a redacting surface. Never print auth/session state or SecretRef resolutions.
5. Validate the complete candidate against the active schema.

## Fail-closed baselines

Dedicated number: use `dmPolicy: "pairing"`, `groupPolicy: "disabled"`, `configWrites: false`, and `sendReadReceipts: false`.

Personal number: use `dmPolicy: "allowlist"`, only the protected verified self E.164 value in `allowFrom`, `selfChatMode: true`, `groupPolicy: "disabled"`, `configWrites: false`, and `sendReadReceipts: false`. Strict self-only mode uses `allowlist`. If the owner separately approves additional DM senders, `pairing` may replace `allowlist` while the verified self number remains allowed; pairing approval stays a separate gate. Never put the real number in examples or reports.

Do not add wildcard allowlists, `groups`, `groupAllowFrom`, or open policies initially. For multiple approved DM senders, consider `session.dmScope: "per-channel-peer"` or `"per-account-channel-peer"`.

## Backup and rollback

Before a write or relink, obtain approval for exact config, plugin, link, and restart scope. Back up config with restrictive permissions. Back up WhatsApp credentials only as opaque sensitive state after approval; never open, parse, quote, upload, or report auth files. Prepare rollback. Logout is destructive and requires approval and a recovery plan.

## QR linking

Use supported onboarding, channel login, or local Control UI. Starting/forcing login, account access, QR display, and linking are approval-gated. A QR is a temporary credential: render only on the approved trusted display, never paste or upload it, and delete it after scan, cancellation, timeout, replacement, or success. Clear any clipboard copy. Delete an expired artifact before generating another.

### Active Gateway RPC fallback

Standalone login may fail when unrelated active SecretRefs cannot resolve in that command environment. Do not expose, flatten, disable, or replace them. If the running Gateway is healthy and has the plugin loaded, use authenticated `web.login.start` and `web.login.wait` RPCs on a trusted non-logging local surface. Use `force: false` initially; force requires separate approval because it replaces the login attempt. Bound timeouts and delete the QR after success or failure.

## Bounded verification

1. Verify Gateway health and schema-valid config.
2. Verify plugin loaded and account present.
3. Verify linked, then connected/running with an active listener. Treat `connected: false` as not ready even when linked; treat `not linked` as a login/QR state, not a send-retry condition.
4. Review short redacted logs for auth, reconnect, duplicate consumer, session replacement, or listener errors.
5. Run one approved self-chat (personal) or owner DM (dedicated).
6. For pairing, approve only a fresh user-confirmed code; expired/replaced codes must not be approved.
7. Send one approved reply in the same DM and verify it without printing number, target ID, or message body.

Record only status classes, non-sensitive account label, test type, timestamp, and success/failure.