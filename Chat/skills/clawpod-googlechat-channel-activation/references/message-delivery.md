# Google Chat message delivery and threading

This reference does not authorize a live send, upload, reaction, pairing approval, policy expansion, or account access. Obtain exact target, account, content, and test approval first.

Use `users/<id>` for direct targets and `spaces/<id>` for Spaces. The service account is used for outbound Chat API access. Confirm channel health before delivery.

Inbound agent selection follows bindings. Session storage follows global routing rules: DMs use the configured `session.dmScope` and default to the selected agent's main session; Spaces use channel/group isolation. Google Chat's incoming thread resource is retained as reply context. Typing mode `message` sends a temporary message in the incoming thread and normally edits it into the first response chunk. Later chunks and attachments use the reply pipeline's resolved thread target. `replyToMode` affects reply-tag behavior; it does not guarantee every general outbound message is threaded. Verify the active runtime behavior instead of asserting universal threading.

`typingIndicator: "reaction"` requires user OAuth, which service-account auth does not support; the current runtime warns and falls back to message mode. Use `none` when a temporary typing message is undesirable.

Current text defaults are a 4000-character chunk limit and length-based chunking; verify the active config. Explicit file delivery uploads through the Chat API, is capped by `mediaMaxMb`, and accepts thread targeting. Reactions require `actions.reactions: true` and the supported action surface.

For a bounded test, use one approved DM first, verify one assistant reply, correct agent/session routing, no repeated pairing challenge, expected thread placement, and no leaked diagnostics. Test a Space, file, reaction, chunking, multi-account route, or unthreaded general send only under separate approval. Record message IDs or content only when necessary and approved; otherwise record redacted success/failure and timestamps.