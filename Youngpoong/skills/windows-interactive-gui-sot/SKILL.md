---
name: "windows-interactive-gui-sot"
description: "Safely capture Windows Session 1 GUI without disrupting user"
---

# Windows Interactive GUI SoT

Use this skill whenever working with GUI apps on a Windows OpenClaw node, especially when the user expects the agent to see the same desktop they see.

## Non-Negotiable Rules

- Establish the UI source of truth before acting.
- Do not infer GUI state from process status, task result codes, or hidden window handles.
- If the agent cannot see the same screen as the user, report that limitation immediately.
- Do not use visible `.cmd` Scheduled Task wrappers for GUI capture or automation unless the user explicitly approves the disruption.
- Do not use SnippingTool for unattended capture unless validated for the current desktop, because it can display overlays and fail to populate the clipboard.
- Do not read or print environment variables, tokens, passwords, private config, or secret values.
- Do not kill SAP, OpenClaw node, explorer, dwm, or user apps unless explicitly approved.

## SoT Checklist

Before GUI work:

1. Confirm the Windows node is connected.
2. Confirm the target app and OpenClaw node process are in the interactive user session.
3. Capture or inspect the target UI directly.
4. If capture fails, ask for a user screenshot or stop.
5. Separate verified facts from assumptions in the report.

Evidence to collect:

- Node connection status and capabilities.
- `SessionId` and `UserInteractive` for capture process.
- Target window class/title/rectangle.
- Capture log showing success or failure.
- Cleanup result for helper tasks/processes.

## Preferred No-Visible-Console Capture Pattern

Use this pattern when SSH/Session 0 cannot capture the user's desktop but an interactive user session exists.

1. Pre-stage files on the Windows host, for example under `C:\ocap`:
   - `capture_hidden.ps1`
   - `run_capture_hidden.vbs`
2. Use a short Scheduled Task action:
   - `wscript.exe "C:\ocap\run_capture_hidden.vbs"`
3. The VBS must launch PowerShell hidden and wait for completion:

```vbscript
Option Explicit
Dim sh, rc
Set sh = CreateObject("WScript.Shell")
rc = sh.Run("powershell.exe -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -WindowStyle Hidden -File ""C:\ocap\capture_hidden.ps1""", 0, True)
WScript.Quit rc
```

4. The PowerShell script must:
   - write a log at the first line,
   - set `UserInteractive` evidence,
   - try DPI awareness,
   - enumerate windows with `EnumWindows`, `IsWindowVisible`, `IsIconic`, `GetWindowText`, `GetClassName`, `GetWindowRect`,
   - select the intended visible target window,
   - capture with `CopyFromScreen`,
   - write `RESULT=OK` or `RESULT=FAIL`,
   - exit with a useful code.
5. Wait up to 15-20 seconds for a `RESULT=` line or image file.
6. Retrieve images with base64 if `scp` cannot handle the Windows username/path.
7. Delete only temporary helper tasks. Leave logs/images when useful for audit, or clean them after retrieval if requested.
8. Verify no helper `wscript.exe` or `powershell.exe` remains by filtering command line for the helper filenames.

## SAP GUI Window Targeting

For SAP GUI on Windows, prefer the real SAP frontend window:

- Class: `SAP_FRONTEND_SESSION`
- Title commonly: `SAP`
- Select only visible, non-minimized windows with width and height greater than 100.
- If multiple candidates exist, select the largest area and log all candidates.
- Do not treat `saplogon.exe` process status, `MainWindowHandle=0`, or task result `0` as proof of UI state.

## Reporting Template

Report concisely:

- What was attempted.
- Whether user-visible disruption occurred.
- Verified SoT facts: session, window class/title/rect, result bytes.
- What was not verified.
- Cleanup performed.
- Next safe action.

## Recovery

If hidden capture fails:

1. Check whether log and image files exist.
2. Check helper task status and helper process command lines.
3. Do not retry visible methods automatically.
4. Ask for approval if fallback may show windows, steal focus, click, type, or interrupt the user.
