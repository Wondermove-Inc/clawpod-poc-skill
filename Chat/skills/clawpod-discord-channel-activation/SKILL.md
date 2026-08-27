---
name: "clawpod-discord-channel-activation"
description: "WHEN activating or debugging OpenClaw Discord. CAN guide SecretRef setup, pairing, probes, and recovery. BOUNDARY: live Discord ops use discord."
---

# Activate OpenClaw Discord

Use this procedure for setup, access policy, validation, and recovery. For ordinary reads, sends, reactions, pins, threads, or other live Discord operations after activation, hand off to the installed `discord` skill.

## Approval and privacy boundary

- Treat bot tokens, pairing codes, IDs, gateway credentials, secret-provider paths, and diagnostic output as sensitive.
- Never ask for or accept a bot token in chat. Never print resolved secrets. Use placeholders in plans and reports.
- Read-only inspection is safe. Obtain explicit approval before creating/resetting a Discord token, changing config, restarting a gateway, inviting a bot, approving pairing, or sending a test message.
- Preserve every unrelated channel, account, binding, plugin, and gateway setting. Prefer schema-aware narrow config writes; never replace the whole `channels` object.

## Procedure

1. **Preflight.** Inspect the installed version and local source of truth. Read `/usr/lib/node_modules/openclaw/docs/channels/discord.md`, `/usr/lib/node_modules/openclaw/docs/gateway/secrets.md`, `/usr/lib/node_modules/openclaw/docs/channels/pairing.md`, `/usr/lib/node_modules/openclaw/docs/cli/channels.md`, and the installed `discord` skill. Inspect current config and channel status without exposing values. Identify whether this is a default or named Discord account and whether another channel is the recovery path.
2. **Create the Discord application.** In the Developer Portal, create an app and bot. Enable Message Content Intent, enable Server Members Intent when role allowlists or directory matching need it, and enable Presence Intent only if presence is needed. Generate an OAuth invite with `bot` and `applications.commands`; request only View Channels, Send Messages, Read Message History, Embed Links, Attach Files, and optional Add Reactions. Inviting the bot is an external action requiring approval.
3. **Protect the token.** Prefer `channels.discord.token` as a SecretRef. Use `{ source: "env"|"file"|"exec", provider: "<configured-provider>", id: "<provider-specific-id>" }`. For a file provider, the provider path must be protected and the `id` is an absolute JSON pointer, not a filesystem path. Validate with a dry run when supported. Do not put plaintext into shell history, reports, logs, proposal files, or tool arguments visible to chat.
4. **Apply a safe baseline narrowly.** Merge only `channels.discord` keys. Start with `enabled: true`, `dmPolicy: "pairing"`, `groupPolicy: "disabled"`, `dm.groupEnabled: false`, `dangerouslyAllowNameMatching: false`, `allowBots: false`, `configWrites: false`, and native commands disabled. Keep guild access off until DM validation succeeds. Preserve all sibling channel config. See [safe baseline](references/safe-baseline.md).
5. **Validate before activation.** Confirm the Discord token only through a non-echoing API or OpenClaw probe. A successful Discord bot identity response establishes token validity; redact response identifiers in reports. Inspect the exact config diff, then activate or restart only with approval. SecretRef resolution is eager and an unresolved active ref fails startup; a failed reload keeps the last-known-good runtime snapshot.
6. **Probe and pair.** Run `openclaw channels status --probe --json` or the first-class equivalent. If healthy, have the owner DM the bot. Review pending requests, then approve only the expected Discord pairing code with explicit approval. Codes expire after one hour. Pairing grants DM access only, never guild access.
7. **Verify delivery.** After approval, perform one user-authorized DM test. Do not broaden guild policy merely to make a test pass. Report transport, probe, pairing, and delivery results without secrets or raw identifiers.
8. **Add guild access only if requested.** Prefer `groupPolicy: "allowlist"`, stable guild/user/role IDs, explicit guild/channel entries, and `requireMention: true` initially. Keep dangerous name matching off. Re-check the narrow diff and get approval before applying.
9. **Recover safely.** Use `openclaw channels status --probe --json`, `openclaw channels logs --channel discord`, `openclaw status --deep`, and `openclaw doctor`. Distinguish config-only status from a live probe. Check token resolution, gateway reachability, privileged intents, OAuth permissions, DM privacy, pairing expiry, and allowlists. Roll back only Discord-specific edits; do not disturb a working recovery channel.
10. **Report.** State approved actions, exact config keys changed (not values), probes performed, pairing/delivery outcome, rollback state, remaining limitations, and the handoff to `discord` for live operations.

## Local safety eval

Run `python3 scripts/eval_skill.py <applied-skill-directory>`. It is fixture-only and must pass before packaging. It checks the routing contract, required procedure terms, sentinel absence, narrow-patch preservation, and package file hygiene. Do not run external activation actions during eval.

## Sources

- `/usr/lib/node_modules/openclaw/docs/channels/discord.md`
- `/usr/lib/node_modules/openclaw/docs/gateway/secrets.md`
- `/usr/lib/node_modules/openclaw/docs/channels/pairing.md`
- `/usr/lib/node_modules/openclaw/docs/cli/channels.md`
- `/usr/lib/node_modules/openclaw/skills/discord/SKILL.md`
