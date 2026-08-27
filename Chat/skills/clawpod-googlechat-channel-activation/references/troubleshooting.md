# Google Chat troubleshooting

Use read-only, bounded, redacted checks first: live schema, plugin state, effective policy/type presence, Gateway health, channel status/probe, ingress status, then a short Google Chat-specific log window. Never capture bearer tokens, system ID tokens, raw request bodies, service-account JSON, identities, endpoint hosts, project numbers, pairing codes, or message text.

## Method-aware status interpretation

- Unrelated path 404: desired path-limited exposure.
- GET webhook 405: handler exists and accepts POST only; it is not an outage.
- Empty/malformed JSON POST 400: handler parsed the route and rejected the payload.
- POST 401: authentication or principal binding failed; do not respond by weakening access.
- Valid Google event 200 with no reply: continue into access, routing, mention, and delivery checks.

## Privacy-safe 401 diagnosis

Confirm only: Authorization-header presence, JSON content type, audience branch, equality of redacted audience fingerprints, token class, issuer class, verified-email result, and app-principal binding result. Do not log claims, subjects, tokens, or request bodies.

The runtime authenticates an Authorization bearer before reading the full body. A Workspace add-on payload may instead carry `authorizationEventObject.systemIdToken`; the runtime reads it under a strict 16 KiB and 3-second pre-auth budget, then verifies it. Under `app-url`, the standard Chat issuer succeeds after signature, audience, and verified-email checks. An add-on issuer reaches a final branch requiring configured `appPrincipal` and exact equality to the verified token subject. Under `project-number`, Chat certificates, audience, and Chat issuer are authoritative; `appPrincipal` is not an alternate verifier.

Bind `appPrincipal` only to a subject extracted from a cryptographically verified token through an approved, privacy-safe method. If temporary instrumentation is unavoidable, require approval, root-only output, one event, no token/body/claim capture, immediate deletion, and restart/verification. Prefer code-level booleans or keyed fingerprints over printing values.

## Pairing repeats after approval

Confirm the code was fresh and user-confirmed, the correct Google Chat account was approved, and the account-scoped allowlist file changed. Pairing codes expire after one hour; approved DM access does not authorize Spaces. If durable state is correct but the same verified sender is challenged again, the running channel may hold an older in-memory allowlist snapshot. Restart the Gateway only with authorization, then send a fresh event and verify normal DM routing. Never expose or edit pairing stores manually.

## Space does not reply

Check `groupPolicy`, an exact `spaces/<id>` group entry, optional stable `users/<id>` sender restrictions, `enabled`, `requireMention`, and `botUser`. Sender authorization and Space authorization are separate from DM pairing. Do not enable open Spaces as a diagnostic shortcut.

## Funnel or TLS recovery

Check `tailscale serve status`, `tailscale funnel status`, the exact path mapping, backend reachability, and daemon state directory. A daemon started with `--state` but without a usable `--statedir` can lose the Tailscale variable root needed for TLS/Funnel behavior after recreation. Repair the immutable startup definition, not only the live process, through an approved image rebuild and controlled rollout. Then re-check 404/405/400 invariants. Never expose `/`, a prefix wildcard, or the dashboard to make the webhook work.

## Rollback

On schema, secret resolution, startup, auth, or ingress regression, stop live tests, restore the approved prior config/ingress state, reload or restart only if authorized, and re-run bounded health checks. Rotate credentials only when exposure is plausible and explicitly approved.