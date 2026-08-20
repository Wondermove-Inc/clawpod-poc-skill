# Test plan

## Inventory

- `test_contracts.py`: contract and failure-path tests, including CTS single-sheet placement.
- `test_full_e2e.py`: complete offline workflows, including validation of accepted and duplicated CTS evidence placement.

## Contract plan

Validate `harness.json` schemaVersion, required command surface, exact safety classes, strict input schemas without nested descriptions, output-root confinement, executable arbitrary-CWD entrypoint, JSON-only stdout, non-zero JSON failures, and fail-closed behavior. Exercise template inspection and validation against malformed/non-XLSX inputs.

Source image contracts additionally reject traversal/out-of-root paths, missing files, non-PNG/JPG/JPEG files, invalid anchors, and unknown image object keys.

CTS contracts require `workbookId=cts` in both source bundle and mapping, exactly one sheet titled `증빙`, exactly one full-desktop evidence image on that sheet, and zero images on `CTS 리스트` or request-detail sheets. Missing, duplicate, or misplaced CTS images fail closed.

## E2E plan

### Workflow: sanitized monitoring workbook

Simulates building a small monitoring workbook from a fixture source bundle and an explicit mapping, without SAP or credentials.

Operations chained:

1. Verify Python, OpenPyXL, and LibreOffice readiness.
2. Inspect the sanitized template.
3. Build a new workbook with OpenPyXL from source rows and mappings.
4. Validate OOXML ZIP/XML, sheet order/visibility, links, VBA, defined names, formulas, images, row reconciliation, and hashes.
5. Render through real headless LibreOffice.
6. Verify the resulting PDF magic bytes, size, and SHA-256.

### Workflow: embedded evidence image

Build a workbook from a source sheet declaring a local PNG anchored at `A10`, then verify the build response image count and source SHA-256 metadata, absence of source paths in that metadata, and the saved OOXML image anchor and dimensions through OpenPyXL.

### Negative workflow

Reject traversal/out-of-root output, undeclared source sheets, reconciliation mismatches, malformed packages, hidden content where forbidden, and stale/incorrect expected hashes.

For CTS, also validate an existing workbook with `--workbook-id cts`, accept one image on `증빙`, and reject a duplicate image on a request-detail sheet.

## Backend requirements

No SAP calls, login, credentials, network, simulated renderer, or production side effects. Rendering must invoke the installed LibreOffice executable and fail if it is unavailable.

## Test results

Command:

```text
python3 -m pytest -v --tb=short /workspace/harnesses/sap-monitoring-workbooks/tests
```

Result: **28 passed, 0 failed** in **16.61s**.

CTS refinement coverage added:

- accepted exactly one full-desktop image on the single `증빙` sheet
- rejected missing evidence
- rejected duplicate/misplaced evidence on `CTS 리스트` and request-detail sheets
- validated existing CTS workbooks with `--workbook-id cts`

Validated areas:

- manifest command and safety-class contracts
- strict input schemas and output-root confinement
- executable arbitrary-CWD entrypoint
- JSON-only non-zero failures
- traversal and malformed package rejection
- sanitized template inspection
- full build, validation, and real LibreOffice rendering workflow
- hidden content, formula/reconciliation mismatch, and overwrite rejection

Gateway validation subsequently passed with zero issues after correcting boolean flag and path argument schema types.
