# WhatsApp troubleshooting

Use the smallest read-only check first. Never expose QR payloads, auth/session files, pairing stores, phone numbers, chat IDs, private messages, raw config, or resolved secrets.

## Diagnostic order

Check live schema, redacted config/plugin state, Gateway health, `channels.status`, then a short WhatsApp-specific log window. Change one variable at a time, with approval and rollback ready.

## Plugin missing or standalone CLI fails

Distinguish not-installed, disabled, load failure, and schema failure. Install/enable only the approved trusted plugin. If standalone login fails because unrelated active SecretRefs are unresolved, do not print, flatten, disable, or rewrite them. A healthy active Gateway uses its last activated in-memory secret snapshot. Use authenticated active-Gateway `web.login.start`/`web.login.wait` on a trusted non-logging display. Standalone success does not prove active Gateway state, and standalone failure does not invalidate a healthy snapshot.

## Not linked, connected false, or QR expired

`not linked` means credentials are absent or unusable: after approval, use bounded trusted login and one protected QR. `linked` with `connected: false` means no ready listener: diagnose Gateway, runtime, network, and reconnect state before relinking. Do not send in either state. Delete expired/superseded QR artifacts before replacement. Force regeneration requires approval.

## Duplicate consumer, reconnect, or session loss

The Gateway owns the socket and reconnect loop. Stop any second Gateway, listener, or competing login flow before recovery. Check Node runtime, network/DNS/TLS, proxy environment, and bounded logs. If logs show session replacement, logout elsewhere, invalidated credentials, or unrecoverable auth failure, stop sends. Relink or restore opaque auth state only after approval and rollback planning. Never inspect or quote session files.

## No active listener on send

Linked credentials are insufficient. Verify the selected account is enabled, connected, and has an active listener. Do not retry repeatedly; restore listener health first.

## DM ignored or pairing repeats

Check `dmPolicy`, normalized `allowFrom`, self handling, and pending pairing state. Codes expire after one hour and pending requests are capped. Approve only a fresh user-confirmed code; expired or superseded codes require a new request. Unknown-sender content is not processed before approval. For personal mode verify `selfChatMode: true`; never discover the number from auth files.

## Group ignored

Groups are disabled by baseline. If approved, check `groupPolicy`, `groupAllowFrom`/`allowFrom`, `groups`, mention/reply activation, and duplicate JSON5 keys. Sender authorization precedes mention gating; DM pairing does not authorize groups.

## Rollback or exposure

Restore protected config and opaque credentials only under the approved rollback, then validate and restart/reload only if approved. If QR or auth state may be exposed, stop activity, record only non-secret metadata, obtain approval to logout/revoke/relink, replace affected state, and retest health before sending.