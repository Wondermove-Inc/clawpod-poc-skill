# Sensitive Handling Baseline

Use this baseline for Notion indexing and report drafting.

## Never expose or store

- Notion tokens, OAuth secrets, API keys, passwords, environment variables, private config, device identity keys, gateway/NATS/OAuth tokens.
- Raw HR-sensitive or person-level source text.
- Individual compensation, payroll, tax, pension, benefit, evaluation, grievance, disciplinary, health, family, candidate, contact, account, or identifier details.

## Masking rules

- Person names and identifiers: replace with `[PERSON]` unless explicitly approved and necessary.
- Organization/team names may remain when not person-sensitive.
- Notion IDs: use full IDs only for operational target verification; otherwise prefer short prefixes.
- Small groups: if n < k, default k = 5, suppress or mark `소규모 그룹 마스킹`.
- Numeric sensitive data: use aggregate, range, band, median, or percentage only when de-identified and k-safe.
- Source excerpts: keep short, non-sensitive, and paraphrased when possible.
- Sensitive pages: index minimal metadata plus sensitivity flag unless de-identified summary is explicitly approved.

## Output safety checklist

Before chat/report/memory/wiki/Workboard output:
1. No secrets or env values.
2. No raw HR-sensitive source text.
3. No individual compensation/payroll/tax/pension/benefit/evaluation/grievance/candidate details.
4. Small groups masked.
5. Claims traceable to safe source metadata.
6. Approval needs and blockers stated without exposing sensitive content.
