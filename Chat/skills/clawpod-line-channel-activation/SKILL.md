---
name: "clawpod-line-channel-activation"
description: "WHEN activating/debugging OpenClaw LINE. CAN guide safe setup, webhook, pairing, recovery. BOUNDARY: live ops use channel tools; other channels use theirs."
---

# Activate OpenClaw LINE

Use this workflow for setup and recovery, not routine messages. Read [references/sources-and-recovery.md](references/sources-and-recovery.md) before changing account, exposure, or credentials. Use `scripts/eval_skill.py` only for local fixture evaluation.

## Boundaries

- Inspect current local docs and config schema first. Treat the installed version as runtime truth; note conflicts with official LINE guidance.
- Obtain explicit approval before creating an Official Account, selecting a Provider, accessing credentials, changing config/restarting, exposing or changing Funnel/webhook routes, approving pairing, or sending a test.
- Provider assignment is irreversible: show the selected Provider and warn it cannot be changed or de-assigned, then require explicit confirmation.
- Never print, chat, log, report, or embed tokens, secrets, LINE IDs, pairing codes, gateway tokens, or environment-specific URLs/paths. Use protected secret tooling or regular files owned by the service user with mode `0600`; reject symlinks.
- Make narrow patches. Preserve sibling channels, plugins, gateway settings, and every existing Funnel route, especially `/googlechat`. Never replace the whole config or Funnel map.
- Default to `dmPolicy: "pairing"`, `groupPolicy: "disabled"`, and a dedicated `/line/webhook`. Do not use open policies or broad root exposure without a separately justified approval.
- Hand live LINE text/media/cards and all other account actions to the available channel/provider tools. Route Slack, Telegram, WhatsApp, Discord, and Google Chat activation to their skills.

## Workflow

1. **Preflight:** record OpenClaw version, service user, config location, current `channels.line`, plugin state, listener, and Funnel route map. Redact values. Confirm rollback copies/commands without exposing secrets.
2. **Account model:** a personal LINE account or email may register a Business ID. Create/select a LINE Official Account, then enable Messaging API in Official Account Manager. Do not instruct direct Messaging API channel creation in Developers Console; that ended 2024-09-04.
3. **Provider checkpoint:** display only Provider name/organization context. Explain immutability and cross-provider user-ID implications. Stop for confirmation before assignment.
4. **Credentials:** obtain Channel access token and Channel secret through a protected path. Prefer `tokenFile`/`secretFile`; require regular non-symlink files, correct ownership, mode `0600`, and paths outside reports/temp/shared trees. Never read values for reporting.
5. **Schema-first baseline:** verify current `channels.line` schema, then narrowly merge `enabled: true`, `tokenFile`, `secretFile`, `dmPolicy: "pairing"`, `groupPolicy: "disabled"`, and `webhookPath: "/line/webhook"`. Preserve all unrelated keys. Validate config before an approved restart.
6. **Webhook exposure:** inventory existing HTTPS/Funnel routing. Add only `/line/webhook` to the local gateway target, preserving `/googlechat` and all other routes. Never expose `/`, admin surfaces, or a wildcard. Record rollback and stop for approval before applying.
7. **Read-only checks, then approved changes:** verify protected file metadata, plugin/config validity, local listener, and redacted status. After approval, restart and verify health. Check the token with LINE's token-verification endpoint without printing it. Expect HTTP 200; treat 401 as wrong/expired/revoked token or wrong channel.
8. **Webhook checks:** verify local and public exact path. OpenClaw handles GET verification and POST events; root and unrelated paths should remain 404. Configure the HTTPS webhook URL in LINE Developers Console, click Verify, then enable Use webhook only with approval.
9. **Friend and DM:** show the Official Account QR code for the human to scan. Warn that greeting/auto-response defaults may duplicate bot replies; recommend disabling them in Official Account Manager, with approval. Have the user DM the account, inspect a redacted pending request, approve the pairing code only with approval, then perform one approved minimal DM test through channel tools.
10. **Report:** include versions, redacted config keys, file mode/regular-file checks, preserved sibling channels/routes, HTTP status only, webhook-path isolation, pairing/test outcome, rollback, and remaining risks. Never include secret values or stable LINE IDs.

## Recovery

- **401:** confirm token type, channel, expiry/revocation, file ownership/mode, and service-user readability; rotate only with approval.
- **404/405:** compare Console URL, `webhookPath`, proxy/Funnel path and method; GET verifies, POST carries events. Do not broaden routing.
- **Signature mismatch:** confirm the secret belongs to the same channel and no proxy/body parser changed raw bytes before HMAC-SHA256 verification. Reissue secret only after impact review and approval.
- **Pairing expired/missing:** ask for a fresh DM, list redacted pending requests, approve the new code with approval; never reuse or report codes.
- **Route clobbering:** stop, restore the captured route map, verify `/googlechat` and other routes, then add only `/line/webhook`.
- **Duplicate replies:** disable Greeting messages and Auto-reply messages in Official Account Manager, with approval, or clearly partition behavior.

Run `python3 scripts/eval_skill.py --skill-dir . --json-out <safe-path>` after edits. A pass is fixture-only and does not prove live LINE connectivity.
