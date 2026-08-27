# Telegram onboarding

## Gather without exposing secrets

Confirm the desired bot identity, DM access model, whether groups are needed, and whether public webhook ingress already exists. Ask the user to create the bot with the exact official `@BotFather` account using `/newbot`. Never ask them to paste the token into chat. Capture it directly in protected secret storage.

Telegram does not use `openclaw channels login telegram`; the Gateway reads the configured credential.

## Schema-first preflight

Before drafting or writing config:

1. Call Gateway `config.schema.lookup` for `channels.telegram` and `secrets`.
2. Drill into every proposed field, especially `botToken`, `dmPolicy`, `groupPolicy`, and any webhook fields.
3. Read effective config only through redacted tooling.
4. Check Gateway and channel status before changing state.

The live schema is authoritative. Current core paths include `channels.telegram.enabled`, `botToken`, `dmPolicy`, `allowFrom`, `groupPolicy`, `groupAllowFrom`, `groups`, `webhookUrl`, `webhookSecret`, `webhookPath`, `webhookHost`, and `webhookPort`.

## Choose transport

Prefer Long Polling. It is the default and needs no public inbound endpoint.

Choose webhook mode only when explicitly required. `webhookUrl` requires `webhookSecret`. The local listener defaults to loopback, path `/telegram-webhook`, and port `8787`; verify these against the live schema. Treat any public URL, reverse proxy, TLS, non-loopback bind, firewall, or DNS change as a separate approved security change.

## SecretRef-only credential design

Use the supported object shape:

```json5
{ source: "env" | "file" | "exec", provider: "<provider>", id: "<provider-specific-id>" }
```

Define the matching provider under `secrets.providers`. For a file provider, use a protected regular file and a JSON-pointer `id`; validate ownership and permissions. For exec providers, use an absolute trusted executable with no shell. Never put a token or webhook secret in the config example, token file, environment-specific path, report, or test command.

Run SecretRef preflight/audit using the supported OpenClaw secrets workflow. Active unresolved refs fail activation. Runtime sends use the active secret snapshot; reload secrets through the supported Gateway mechanism after rotation.

## Fail-closed baseline

Adapt only after live-schema verification:

```json5
{
  secrets: {
    providers: {
      "<provider>": {
        source: "file",
        path: "<protected-secret-store-path>",
        mode: "json"
      }
    }
  },
  channels: {
    telegram: {
      enabled: true,
      botToken: {
        source: "file",
        provider: "<provider>",
        id: "/telegram/botToken"
      },
      dmPolicy: "pairing",
      groupPolicy: "disabled",
      configWrites: false
    }
  }
}
```

Do not add `groups`, wildcard allowlists, or webhook settings to the initial baseline. If durable owner-only DM access is approved later, use verified numeric user IDs with `dmPolicy: "allowlist"` and a non-empty `allowFrom`.

## Backup, apply, and rollback

Before a write:

1. Obtain explicit approval for the exact scope.
2. Create a timestamped backup with restrictive permissions; do not copy resolved secret values into it.
3. Prepare rollback to the prior `channels.telegram` and `secrets` state.
4. Validate the complete candidate against the live schema and SecretRef resolvability.
5. Apply the smallest supported config patch.
6. Reload/restart only if needed and separately approved.

If validation, secret activation, Gateway health, or Telegram authentication fails, stop, restore the backup, revalidate, and report redacted diagnostics.

## Bounded verification gates

Run in order:

1. Gateway health and config validation.
2. Secret audit/resolution without printing values.
3. `openclaw channels status` and, when safe, `--probe`.
4. Bounded log review for Telegram startup/auth/polling/webhook errors.
5. One user-approved DM to the bot.
6. If pairing is selected, list requests and approve only the user-confirmed code.
7. One approved outbound reply in that DM.

Do not test groups, webhooks, commands, files, reactions, or broad delivery unless each scope is explicitly approved.