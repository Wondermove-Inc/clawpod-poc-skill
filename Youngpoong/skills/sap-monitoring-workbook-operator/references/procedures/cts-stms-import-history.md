# CTS STMS Import History evidence

## Purpose

Produce the one monthly SAP evidence image used by a CTS workbook.

## Approved read-only path

1. Confirm approved environment YPD, client 700, month, timezone, and manifest hash.
2. Log in through the existing approved `sap-yp-login` capability. Do not handle credentials here.
3. Open STMS.
4. Open Import Overview.
5. Open Import History.
6. Select target system YPP while remaining in the approved YPD/700 session.
7. Set the approved month from the first day `00:00:00` through the last day `23:59:59`.
8. Verify the result title shows system YPP, the filter shows the approved month, and the entry count agrees with the visible/result data.
9. Capture the entire Windows desktop once, with SAP result context and bottom-right taskbar date/time visible.
10. Record source dimensions, PNG SHA-256, exact-second capture timestamp with offset, timezone, and visible clock text.

## Workbook placement

- Embed exactly one approved monthly SAP image in the single sheet titled `증빙`.
- Embed zero SAP images in `CTS 리스트`.
- Embed zero SAP images in request-detail sheets matching `^YPD[Kk][0-9]+$`.
- Do not duplicate or reuse prior-month/reference screenshots.
- Preserve original bytes; resize only with aspect ratio preserved.

## Fail closed

Stop when the system/client/target/month differs, the query has not been freshly run, a popup is unresolved, the full taskbar clock is not visible, `증빙` is missing or duplicated, image count is not exactly one, or any other sheet contains an image.
