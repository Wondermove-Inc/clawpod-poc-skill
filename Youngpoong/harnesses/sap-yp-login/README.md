# sap-yp-login trusted Harness

`recover-warning-popup` is a fail-closed SAP GUI recovery command. It inspects the active session and visible modal object tree, emits sanitized before/after JSON, and can press at most one exact code-owned button. Runtime callers cannot supply or broaden the allowlist.

The production allowlist is intentionally empty until an exact warning/information popup fingerprint is proven from trusted sanitized evidence. Unknown or ambiguous dialogs, and OTP/MFA, certificate, password/account, security, save/delete/overwrite/import/release/transport/commit/production mutation confirmations are returned as blocked without action.

```sh
node bin/harness.js recover-warning-popup --expected-system YPP --expected-client 100 --expected-title "SAP Easy Access"
```

This command is an externally visible human-account action when an allowlist entry exists, not read-only. It permits one dismissal and no retry loop. Success requires the same session context, expected YPP/100, no remaining modal, and the expected title after dismissal.

Tests use an explicit fixture-only rule passed directly to the exported recovery engine. That fixture is not reachable through the command interface.
