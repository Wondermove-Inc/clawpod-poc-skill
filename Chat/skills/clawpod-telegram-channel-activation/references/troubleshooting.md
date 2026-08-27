# Telegram troubleshooting

Use the smallest read-only check first. Never print SecretRefs after resolution or paste raw credential-bearing config/logs.

## Diagnostic order

1. Re-run `config.schema.lookup` for the failing path.
2. Validate config and inspect redacted effective values.
3. Check Gateway health and `openclaw channels status`.
4. Use `openclaw channels status --probe` only when a bounded network probe is acceptable.
5. Review a short Telegram-specific log window for skip reasons and errors.
6. Test DNS/HTTPS reachability to Telegram only if startup/auth/polling logs point to networking.
7. Change one variable at a time, with approval and rollback ready.

## Active Gateway versus standalone CLI

Treat the running Gateway's active secret snapshot and channel status as runtime truth. Read-only CLI commands prefer that active snapshot, but if the Gateway is unavailable or resolution is incomplete they may attempt targeted local fallback and report degraded command-local results. A successful standalone audit, local fallback, or direct Bot API probe does not prove that the active Gateway loaded the same SecretRef. Conversely, a local CLI failure does not by itself invalidate a healthy active snapshot. Confirm activation with Gateway health/status and, after an approved rotation, `openclaw secrets reload`; reload failure preserves the last-known-good snapshot.

## Startup, invalid token, or `getMe` failure

- Confirm `channels.telegram.enabled` and that `botToken` is a supported SecretRef in the live schema.
- Audit the provider, file ownership/permissions, JSON pointer, environment allowlist, or exec resolver without revealing values.
- Distinguish resolution failure from Telegram authentication failure in redacted logs. A `getMe`/401-style auth failure after successful resolution means the credential is invalid, revoked, malformed, or belongs to the wrong bot, not that pairing is broken.
- Do not place a token in a shell command or URL to test `getMe`. Use the bounded channel probe or a protected API surface that cannot log the credential.
- Active unresolved refs fail activation. Restore the previous config if a new ref prevents healthy startup.
- Telegram bots are configured by credential, not `openclaw channels login telegram`.
- If exposure or revocation is suspected, stop, obtain approval to rotate through BotFather, update protected storage, reload secrets, and retest Gateway/channel health before pairing or sending.

## Polling and webhook conflict

Long Polling is default. A bot cannot be actively consumed by both a webhook and a poller. If logs show webhook/poller conflict, first verify the intended transport and check for another Gateway or bot process using the same token. For Long Polling, remove webhook configuration only through an approved, supported change and confirm Telegram no longer has an active webhook before restarting one poller. For webhook mode, stop duplicate pollers and verify `webhookUrl` plus SecretRef-backed `webhookSecret`. Never delete a webhook, stop a process, or alter ingress without approval.

For other polling failures, look for Bot API reachability, DNS, TLS, proxy, IPv4/IPv6, or duplicate pollers. Do not weaken media-network protections or enable `dangerouslyAllowPrivateNetwork` as a generic fix. That option weakens SSRF protection and is only for explicitly approved, trusted proxy/fake-IP environments.

## Webhook failure

Confirm live-schema support and presence of both `webhookUrl` and SecretRef-backed `webhookSecret`. Check reverse proxy routing, TLS, public URL/path alignment, and local bind/port. Do not bind externally or alter firewall/DNS without approval. Prefer reverting to Long Polling if public ingress is unnecessary.

## DM ignored, expired pairing, or pairing repeats

Check `dmPolicy`, `allowFrom`, and pending pairing state. Codes expire after one hour and pending requests are capped. Never approve an expired, unconfirmed, or identity-mismatched code; ask the user to send a fresh DM to generate a new request, list pending requests again, and approve only the newly confirmed code. Approval authorizes DMs only. For durable one-owner access, migrate to an explicit numeric allowlist after verifying identity and obtaining approval.

## Group ignored

Groups are intentionally disabled in the baseline. If group use is approved, verify:

- `groupPolicy` is not disabled;
- the negative chat ID is under `channels.telegram.groups`;
- the sender is allowed by `groupAllowFrom`, fallback `allowFrom`, or a per-group/topic `allowFrom`;
- `requireMention` behavior;
- bot membership and Telegram Privacy Mode.

Never put group chat IDs in `groupAllowFrom`. DM pairing-store approvals do not authorize group senders.

## Commands fail

Command authorization still applies even in open groups. Verify sender authorization first. `BOT_COMMANDS_TOO_MUCH` means the menu overflowed; reduce native/plugin/custom commands or disable native menu registration. Network errors during `setMyCommands` usually indicate DNS/HTTPS reachability.

## Safe rollback

On regression, restore the protected backup, validate it, reload/restart only if approved, then verify Gateway and channel health. Record the failing schema path, redacted error class, rollback status, and next hypothesis.