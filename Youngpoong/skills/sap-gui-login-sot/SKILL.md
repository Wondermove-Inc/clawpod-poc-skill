---
name: "sap-gui-login-sot"
description: "SAP GUI login SoT with parameterized targets and fail-closed popup recovery."
---

# SAP GUI Login SoT

Use this skill when learning, documenting, verifying, or safely assisting SAP GUI login workflows on Windows.

## Core Rules

- Visible SAP GUI state and SAP-GUI-MCP object state are the source of truth.
- Do not infer state from process lists, exit codes, old screenshots, or memory.
- Do not click, type, submit, or reuse credentials unless the user explicitly authorized that exact scope or granted a bounded standing approval covering the action.
- Never print, store in ordinary files, log, or paste credentials. Store credentials only with `memory_secret` when explicitly authorized.
- If a credential is needed for execution, use a secret pointer or approved secret injection path only.
- Stop on OTP, MFA, certificate prompts, password-change prompts, unknown security popups, unexpected secondary windows, or mismatched SAP system/client.

## Preferred Harness

Prefer the trusted `sap-yp-login` CLI Harness.

Commands:

- `doctor`, read-only MCP/tool readiness check
- `status`, read-only current SAP session/screen state
- `verify-login`, read-only final SoT check
- `recover-warning-popup`, fail-closed recovery for at most one exact code-owned allowlisted harmless warning/information popup
- `screenshot`, SAP-only screenshot through `sap_screenshot`
- `login`, approved credential use only, requires an injected secret JSON file and is marked `secretUse`, `humanAccountAction`, and `externalSideEffect`

Always run `harness.run.prepare` before an action command and pass the matching approval intent hash. Standing approval may authorize prepared intents within its exact scope, but each recovery attempt remains a separately prepared, bounded human-account action.

## Expected-State Parameters

The harness preserves these defaults:

- expected system: `YPD`
- expected client: `700`
- expected title prefix: `SAP Easy Access`

For an explicitly approved YPP client 100 workflow, pass:

- `expected-system = YPP`
- `expected-client = 100`
- `expected-title = SAP Easy Access`

Use these parameters with `verify-login` and `recover-warning-popup`. For `login`, also select the approved SAP connection description with `system` and client with `client`; expected-state parameters independently control the final SoT check. Never assume a target from ambiguous context.

## Normal Workflow

1. Confirm the requested SAP connection, system code, client, title, and scope.
2. Run `sap-yp-login doctor` to verify MCP and required SAP tools.
3. Run `sap-yp-login status` or inspect SAP GUI state before acting.
4. If a modal interruption exists, apply the popup recovery contract below.
5. If already logged in, run `sap-yp-login verify-login` with explicit expected-state parameters for non-default targets.
6. If login is required:
   - Confirm credential use and the exact target are authorized.
   - Resolve/use only a secret pointer or approved secret injection.
   - Do not accept plaintext CLI password arguments.
   - Run the harness `login` command only through an approval-aware path.
7. Verify final SoT with the same expected-state parameters.
8. Capture evidence with `screenshot --mode sap` when needed.

## Warning popup recovery contract

1. Invoke `recover-warning-popup` only after current SAP state proves a modal interruption.
2. Production recovery is default-deny. A popup may be dismissed only when its title, normalized text set, button id/text, and action exactly match an immutable code-owned allowlist entry created from sanitized, reviewed evidence.
3. Runtime callers may not supply, broaden, or override the allowlist.
4. Capture sanitized before and after session/window/element state. Permit at most one button press and no retry loop.
5. Resume only when the Harness returns `code: RECOVERED`, the modal is closed, the same session context remains, and system/client/title still match the expected target.
6. Stop without action on unknown or ambiguous dialogs; OTP/MFA, certificate, password/account, security prompts; and save, delete, overwrite, import, release, transport, commit, or other mutation confirmations.
7. If the popup remains or the post-dismiss state mismatches, stop and report. A further attempt requires a newly prepared intent.
8. Add a production allowlist entry only after a first occurrence is captured as sanitized evidence and independently reviewed as harmless and non-mutating.

## Final Success SoT

A login is confirmed only when SAP-GUI-MCP reports the explicitly expected system and client plus:

- `transaction = SESSION_MANAGER`
- `program = SAPLSMTR_NAVIGATION`
- `screen_number = 100`
- screen title starts with the explicitly expected title, normally `SAP Easy Access`

Default YPD development success is `YPD` client `700`. Approved YPP production success is `YPP` client `100`. A mismatch is a stop condition, not a warning.

## Secret Storage Pattern

When the user explicitly authorizes saving SAP login information:

1. Use `memory_secret`.
2. Store one structured JSON secret value with keys `sapUser`, `sapPass`, `portalUser`, and `portalPass`.
3. Safe metadata may include service/system/client/label only.
4. Report only safe pointer metadata, never values.
5. For login execution, inject the resolved secret into a temporary file only if required by the harness, then overwrite/delete it immediately.

## Capture Policy

- Prefer SAP-MCP `sap_screenshot` for SAP evidence.
- Full Windows screen capture is separate from SAP login and requires explicit approval.
- If native node capture is unsupported, use only a known helper path/hash and record cleanup policy.

## Stop Conditions

Stop and report when:

- MCP is unreachable or required SAP-GUI-MCP tools are missing.
- SAP GUI scripting state cannot be verified.
- Login fields do not match expected SoT.
- Secondary popup fields do not match an exact production allowlist entry.
- OTP/MFA/certificate/password-change/security prompts appear.
- A mutation confirmation, unknown popup, persistent popup, or post-dismiss mismatch appears.
- Final state does not match the explicitly approved system/client/title.
- Secret store is unavailable or no approved secret injection path exists.

## Reporting Template

- Verified current screen/state:
- Evidence source:
- Harness command used:
- Expected system/client/title:
- Popup recovery: not needed / recovered / blocked
- Secrets used: yes/no, pointer metadata only
- Result:
- Blocker or next action:
