# Workbook integrity standard

Require exact sheet mapping, row reconciliation, period checks, hidden-content inspection, external-link/VBA/defined-name/dangling-name checks, formula validation, image hash/anchor checks, ZIP/XML integrity, real LibreOffice rendering, and Microsoft Excel read-only open/close with no repair or link prompt.

For every `증빙` image, reconcile the original image hash, source dimensions, full-desktop capture metadata, visible taskbar-clock declaration, and aspect ratio. In rendered output, verify that the bottom taskbar and clock remain visible and are not clipped. The validated and delivered file hashes must match.