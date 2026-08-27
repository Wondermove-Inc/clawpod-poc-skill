# WhatsApp message delivery

## Approval and routing gate

Before a live send, obtain approval for exact WhatsApp target, content/media, reply context, and account. Use the WhatsApp-capable messaging/API surface. This activation skill does not authorize or perform live actions. Route Telegram sends to Telegram tooling and Slack sends to Slack tooling.

Prefer self-chat for personal-number testing and verified owner DM for dedicated-number testing. Do not use groups, broadcasts, status chats, contacts, or unrelated conversations.

## Runtime and content

Require an active listener for the selected account. Status and broadcast chats are ignored. Quoted replies may inject private context; use `contextVisibility` hardening where needed.

Text defaults to 4000-character chunks; verify live schema before changes. Media supports image, video, voice-note audio, and documents, but may disclose local data or fetch network content. Confirm source, policy, size, caption, and recipient. Never include QR/auth data or phone lists. Keep `sendReadReceipts: false` during privacy-first activation unless approved.

## Bounded self-chat/DM test

1. Ask the user to send a harmless unique phrase in the approved chat.
2. If pairing is enabled, approve only the fresh user-confirmed code.
3. Confirm intended account, agent, and DM session without quoting content or printing target number/ID.
4. Send one short approved reply through the WhatsApp-capable channel tool/API.
5. Verify using only success/failure and timestamp, then stop.

Pairing codes expire after one hour and authorize DMs only. Do not retain codes.

## Groups and actions

Groups require separate approval, explicit membership, sender authorization, and initial mention gating. DM pairing never grants group authority. Reactions and polls have separate action gates; keep them disabled or unused unless approved. Record only redacted delivery evidence.