# Sources and operator checkpoints

## OpenClaw local source of truth

Inspect these exact locators in the installed release before action:

- `/usr/lib/node_modules/openclaw/docs/channels/line.md` lines 12-18 (architecture/capabilities), 38-58 (setup, HTTPS, raw-body signature safety), 60-95 (config, file credentials, symlink rejection), 115-139 (pairing/policies/ID sensitivity), 210-225 (troubleshooting/related docs).
- `/usr/lib/node_modules/openclaw/docs/channels/pairing.md` (current pairing lifecycle and expiration semantics).
- `/usr/lib/node_modules/openclaw/docs/gateway/security/index.md` lines 586-640 (DM gating, pairing store, open-policy warning).
- Current config schema/type metadata for `channels.line`; schema beats examples when they differ.
- Current channel-routing and Tailscale/Funnel documentation before exposing a path.

The installed LINE doc's old step suggesting direct Messaging API channel creation is superseded by LINE's current official onboarding below.

## LINE official source of truth

Accessed 2026-08-26:

- https://developers.line.biz/en/docs/messaging-api/getting-started/#create-oa: create an Official Account; Business ID may use a LINE account or email.
- https://developers.line.biz/en/docs/messaging-api/getting-started/#using-oa-manager: enable Messaging API in Official Account Manager; select Provider there.
- https://developers.line.biz/en/docs/messaging-api/getting-started/#step-one-enable-use-of-messaging-api: Provider cannot be changed or de-assigned; consider organization and cross-provider user-ID consequences.
- https://developers.line.biz/en/docs/messaging-api/getting-started/#using-console: direct creation in Developers Console ended 2024-09-04.
- https://developers.line.biz/en/docs/messaging-api/building-bot/#issue-a-channel-access-token: access token choices; v2.1 with user-specified expiration is recommended.
- https://developers.line.biz/en/docs/messaging-api/building-bot/#setting-webhook-url: one HTTPS endpoint, publicly trusted certificate, Verify, then Use webhook.
- https://developers.line.biz/en/docs/messaging-api/building-bot/#add-your-line-official-account-as-friend: QR friend add.
- https://developers.line.biz/en/docs/messaging-api/building-bot/#line-manager-settings: greeting and auto-reply defaults can conflict with bot responses.
- https://developers.line.biz/en/docs/messaging-api/verify-webhook-signature/#signature-verification-flow: use the exact raw body and `x-line-signature`, HMAC-SHA256, same-channel secret; reject failures.

## Approval ledger

Record yes/no and actor, never sensitive values, for: Official Account creation, Provider assignment, credential access, config patch, restart, Funnel route, Console webhook change, pairing approval, and test send. Account creation and Provider assignment are human-account actions. Pairing and sends are external side effects. Credential rotation can break production and requires impact review.
