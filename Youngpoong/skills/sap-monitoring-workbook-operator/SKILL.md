---
name: "sap-monitoring-workbook-operator"
description: "SoT-gated recurring SAP CTS workbooks with parity and full-resolution layout validation."
---

# SAP Monitoring Workbook Operator

Use the existing approved skill procedure in full. Add the following mandatory layout-hardening requirements to the CTS workbook layout, font-aware sizing, verification, and recovery contracts.

## Mandatory capture-panel geometry

1. Set final A:I widths before placing evidence images.
2. Compute each capture's rendered bounding box from its final drawing anchor and explicit extent, not from the source image's native pixel dimensions.
3. Place one to three captures in deterministic horizontal panels across the final printable A:I width, preserving 의뢰서, 보고서, 처리서 order. Center a single capture.
4. Preserve aspect ratio. Leave a visible inter-panel gap. No pair of final rendered bounding boxes may intersect, touch, cross the print boundary, or cover metadata cells.
5. After save/reload, recompute all image bounding boxes from workbook drawing geometry and require zero intersections on every YPDK sheet.
6. If width redistribution changes anchors or printable geometry, recalculate all panel positions and extents. Never inherit stale anchors from the source workbook.

## Mandatory full-resolution layout validation

1. Contact sheets and thumbnails are navigation aids only. They cannot establish clipping, readable text, or image non-overlap.
2. Convert the final workbook with real LibreOffice, render every PDF page at no less than 144 DPI, and inspect every page individually at full rendered resolution.
3. Explicitly verify each YPDK page for readable metadata text, intentional wrapping, sufficient row height, visible panel gaps, correct capture order, no overlap, no boundary clipping, no distortion, and no unexpected blank or extra page.
4. Record per-sheet final A:I widths, image count, final bounding boxes, overlap result, and per-page visual result in machine-readable validation evidence.
5. Delivery is prohibited unless workbook cell parity is unchanged, association/regression validation passes, page count is expected, programmatic overlap issues are zero, and individual full-resolution page inspection passes.

## Recurring baseline

For the current nine-column 11pt detail template, begin with A=6, B=11, C=11, D=14, E=9, F=39, G=30, H=30, I=30, then adjust within semantic bounds from actual displayed content. The baseline is not permission to skip content/font measurement or rendered-page validation.

## Recovery

If any overlap or clipping is found, invalidate the layout result, preserve the data-valid workbook as non-final evidence, create a non-overwriting corrected replacement, recalculate image geometry after final widths, rerender all pages, and repeat both programmatic and full-resolution checks.
