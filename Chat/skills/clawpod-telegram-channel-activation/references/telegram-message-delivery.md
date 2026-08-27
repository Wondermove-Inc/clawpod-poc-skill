# Telegram message delivery

## Approval and target gate

Before any live send, obtain approval for the exact Telegram target, message content, media, and whether the message is a reply. Use the Telegram-capable messaging/API surface for the action. This skill does not authorize or perform live delivery.

Prefer stable numeric chat IDs after identity verification. Usernames may resolve to mutable identities and are not durable authorization. Keep Telegram user IDs in `allowFrom` or sender filters; keep negative group/supergroup chat IDs under `channels.telegram.groups`.

## Delivery behavior

Inbound Telegram replies route back to Telegram. DMs, groups, and forum topics have separate sessions. Topic targets preserve the topic/thread identifier. Telegram has no read receipts.

Outbound text is rendered as Telegram-safe HTML; if Telegram rejects formatting, OpenClaw retries plain text. Telegram splits long text according to `textChunkLimit` and `chunkMode`. Link previews are on by default unless `linkPreview: false` is configured.

`replyToMode` controls implicit reply threading (`off`, `first`, or `all`). Explicit reply tags can still request a reply to the current or a specific message. Confirm the intended thread before using them.

## Bounded activation test

After Gateway/channel health passes:

1. Ask the user to DM the bot with a harmless unique phrase.
2. If `dmPolicy` is `pairing`, inspect pending requests and approve only the confirmed code.
3. Confirm the inbound event reaches the intended agent/session without exposing private content.
4. Send one short approved reply to that same DM.
5. Verify delivery from tool result and channel logs, then stop.

Do not use a group, broadcast, file, reaction, poll, command, or webhook as the first test.

## Groups and topics

Groups remain disabled until separately approved. Enabling a group requires both an allowed group entry and a sender policy. DM pairing does not grant group authorization. Prefer explicit group IDs, explicit numeric sender IDs, and `requireMention: true` initially.

Telegram Privacy Mode limits group visibility. Disable it in BotFather or make the bot an admin only when full group visibility is required and approved. After changing privacy mode, remove and re-add the bot for Telegram to apply it.

## Delivery safeguards

Keep `actions.sendMessage` and other action gates as narrow as the use case permits. Confirm media roots and file sensitivity before attachments. Never put credentials in text, captions, filenames, buttons, callbacks, polls, or diagnostic sends. Record only redacted message IDs, target class, timestamp, and success/failure evidence.