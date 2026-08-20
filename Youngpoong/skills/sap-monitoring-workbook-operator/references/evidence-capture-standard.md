# Evidence capture standard

Classify each sheet as source-query, derived, summary, or reference/N/A. Capture system/client/session context, exact selection, result or zero-result state, and exceptions only when applicable.

For every image embedded in an Excel `증빙` sheet:

1. Capture the complete active Windows desktop from the approved interactive user session.
2. Include the visible Windows taskbar and bottom-right date/time in the original image.
3. Reject SAP-window-only screenshots, cropped taskbars, obscured clocks, blank bottom-right regions, and synthetic timestamp overlays.
4. Preserve the original image bytes; allow display scaling only with the original aspect ratio.
5. Record run nonce, ISO-8601 capture time with seconds and offset, IANA timezone, session ID, SAP state, visible taskbar clock text, source width/height, selection/result/image hashes, classification, redaction, and workbook anchor.
6. Validate each image with the trusted Harness `validate-evidence-image` command before workbook build.
7. Fail closed when the taskbar or clock cannot be verified.

Separate raw evidence from redacted executive evidence.