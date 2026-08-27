# Safe baseline and narrow merge

This is a review fixture, not an instruction to overwrite the full config. Replace fixtures only through an approved SecretRef provider.

```json5
{
  channels: {
    discord: {
      enabled: true,
      token: { source: "file", provider: "filemain", id: "/channels/discord/token" },
      dmPolicy: "pairing",
      groupPolicy: "disabled",
      dm: { groupEnabled: false },
      dangerouslyAllowNameMatching: false,
      allowBots: false,
      configWrites: false,
      commands: { native: false }
    }
  }
}
```

Merge only the `channels.discord` subtree into the existing config. A correct narrow patch preserves, byte-for-byte in semantic value, sibling entries such as `channels.telegram`, `channels.slack`, `channels.googlechat`, account maps, bindings, plugins, agents, and gateway settings.

After DM success, guild access may be separately approved and changed to `groupPolicy: "allowlist"` with stable IDs and `requireMention: true`. Pairing remains DM-only.

Source details: `/usr/lib/node_modules/openclaw/docs/channels/discord.md`, `/usr/lib/node_modules/openclaw/docs/gateway/secrets.md`, and `/usr/lib/node_modules/openclaw/docs/channels/pairing.md`.
