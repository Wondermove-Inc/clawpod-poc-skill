# Google Chat onboarding

## Establish the approved scope

Confirm the intended Cloud project, Chat app, trusted operator, DM-only versus Space use, public HTTPS ingress owner, target Gateway/account, rollback owner, and whether the app is already live. Do not record live identities or endpoints.

Google Chat requires an HTTP endpoint. In Google Cloud, enable the Chat API, create a narrowly owned service account, configure the Chat app's interactive features and one common HTTP endpoint, restrict visibility to approved principals, and set the app live only after endpoint validation. Every Cloud Console mutation and key creation is an external change requiring approval.

## Schema and runtime preflight

Inspect the current live schema for `channels.googlechat`, `secrets`, and every proposed field. Check the installed plugin, redacted effective config, Gateway/channel status, and bounded Google Chat logs. Current credential inputs include `serviceAccount`, `serviceAccountRef`, and `serviceAccountFile`; prefer SecretRefs and confirm actual support in the active schema. If `webhookUrl` is present, verify how the active runtime derives the effective path. Configure and expose only one exact path.

## Choose the audience branch

- `audienceType: "app-url"`: set `audience` to the exact public HTTPS webhook URL, including the effective webhook path. Standard Google Chat issuer tokens pass after signature, audience, and verified-email checks. Add-on issuer tokens reach a final verifier branch that also requires exact `appPrincipal` equality with the verified token subject.
- `audienceType: "project-number"`: set `audience` to the Cloud project number. The runtime validates the signed token against Google Chat certificates and the Google Chat issuer. `appPrincipal` does not relax or replace this branch.

Do not infer or transform one audience into the other. Compare redacted fingerprints or operator-confirmed values, never print them. Set `appPrincipal` only for an app-url add-on flow whose verified subject is independently established; missing or mismatched binding must fail closed.

## Credential handling

Store the entire service-account JSON as one protected secret value. Define an env, file, or exec provider under `secrets.providers` and reference it with the schema-supported SecretRef. Active unresolved refs fail activation; successful reload atomically replaces the in-memory snapshot. Never paste JSON into config, split private-key fields into logs, or use a public attachment/link as durable storage.

Placeholder-only baseline, adapt only after live-schema verification:

```json5
{
  channels: {
    googlechat: {
      enabled: true,
      configWrites: false,
      allowBots: false,
      dangerouslyAllowNameMatching: false,
      serviceAccountRef: {
        source: "file",
        provider: "<protected-provider>",
        id: "/channels/googlechat/serviceAccount"
      },
      audienceType: "app-url",
      audience: "<exact-approved-https-webhook-url>",
      webhookPath: "/googlechat",
      dm: { enabled: true, policy: "pairing" },
      groupPolicy: "disabled",
      typingIndicator: "message"
    }
  }
}
```

For project-number delivery, change both `audienceType` and the placeholder audience. Do not add `appPrincipal` unless the app-url add-on verifier branch requires it.

## Exposure and apply

Expose only the exact effective webhook path through Funnel, a reverse proxy, or a tunnel. Avoid prefix wildcards that also publish sibling paths. Make the default route 404 and keep dashboard/control routes private. Before writes, prepare rollback, validate candidate config and SecretRefs, and obtain approval for config, ingress, Cloud, and restart scopes separately.

After apply, verify Gateway health and these method-aware invariants without sending secrets: unrelated path GET returns 404; webhook GET returns 405; malformed or empty JSON POST returns 400. Then use channel status/probe and one approved Google Chat event. A 200 only proves accepted webhook processing; verify the intended agent/session and reply separately.