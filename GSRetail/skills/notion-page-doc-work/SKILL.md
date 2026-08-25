---
name: "notion-page-doc-work"
description: "Org-scoped Notion read/write, safe indexing, cron, masking, reports."
---

# Notion Page Document Work

Use this skill for Notion document work through the official `@notionhq/notion-mcp-server` MCP or equivalent Notion API path. This skill separates integration read access from organization-scoped write authority.

- **Read/search scope:** every Notion page/database/block/row currently accessible to the configured Notion integration through real shared permissions.
- **Write scope:** only the active organization's approved root page and verified descendants.
- **Indexing scope:** all accessible pages outside the active organization's write root are read/index-only through `knowledge-ingestion` safety rules.
- **Daily update check:** mandatory 02:00 Asia/Seoul wake-guard/cron when the runtime supports it, without separate approval.
- **Reports:** use `references/report-template.md` and `references/sensitive-handling.md` for reports written under an approved organization root.

The Notion integration token must come from protected secret injection or preconfigured secure environment. Never paste, log, index, remember, or report plaintext credentials.

## Organization Write Roots

Normalize IDs before checks: remove hyphens, lowercase, require exactly 32 hex chars.

| Organization scope | Agent/team examples | Root ID | Current known title | Write rule |
|---|---|---|---|---|
| Planning & Rewards Team | Paige, Polly, Gloria, Penny, Ben | `361a6be2700280e1bb36e0f762d9e783` | `인사전략팀` | Write only this root or verified descendants. |
| Recruiting Team | Hunter, June, Carter | `215a6be27002821798400173b745e8fd` | `채용파트` | Write only this root or verified descendants. |
| BP Team | Parker, Eva, Blake | `368a6be27002801a8a7bead5b0fd6945` | `인사팀(플랫폼, 전사지원, 홈쇼핑)` | Write only this root or verified descendants. |
| People & Culture Team | Talia, Eden, Harper | `376a6be270028056a523d32c61d08e53` | `인재문화팀` | Write only this root or verified descendants. |

Title mismatch warning: several requested organization labels do not match current Notion titles. Treat root IDs as the proposed authority only after requester/owner confirmation. Before first live write under any mismatched root, explicitly report the mismatch in the dry-run/change plan.

If an agent's organization scope is unclear, stop before any write and ask for the active organization scope. Cross-organization writes are forbidden even when the integration can technically read the target.

## Read/Search Workflow

1. Confirm the task is read/search/index/report/update-check or write.
2. Use Notion search, page retrieve, block children, database retrieve, and database query only for objects accessible to the integration.
3. Treat Notion HTTP 200/MCP success as read access only. It does not imply write authority.
4. Treat unauthorized, forbidden, not found, or permission denied as out of scope.
5. Respect rate limits and Retry-After; avoid tight retry loops.
6. Minimize sensitive content in prompts, reports, logs, memory, wiki, Workboard, and chats.
7. Use `references/sensitive-handling.md` before summarizing or indexing HR-sensitive content.

## Indexing with knowledge-ingestion

For all accessible pages outside the active organization's writable root, do not write. Use `knowledge-ingestion` for safe indexing only.

Index records may contain:
- Notion object ID, type, URL when available.
- Title and parent/source path when known.
- Last edited time.
- Organization/domain tags.
- Short non-sensitive summary or keyword list.
- Sensitivity flag and skipped/blocked reason.

Do not index raw HR-sensitive originals, personal/personnel data, compensation details, payroll/tax records, pension/benefit personal records, candidate records, grievance/evaluation details, health/family/contact/account identifiers, secrets, tokens, environment variables, OAuth data, or private config. If content is sensitive, store only minimal metadata and sensitivity flags unless explicit approval authorizes a de-identified summary.

## Mandatory 02:00 Asia/Seoul Wake-Guard

A daily Notion update check must be registered and maintained at 02:00 Asia/Seoul when the runtime supports wake-guards/cron. This standing behavior is approved by this skill requirement and does not need separate approval.

The wake job may only:
1. Read/search accessible Notion objects.
2. Compare object IDs, titles, and last_edited_time against the prior safe index snapshot.
3. Identify new, changed, removed/unreachable, and possibly renamed objects.
4. Refresh safe `knowledge-ingestion` index candidates.
5. Report counts, safe titles, sensitivity risks, rate limits, and blockers.

The wake job must not contain plaintext secrets, raw sensitive source content, Notion write payloads, permission/share changes, or destructive actions. If wake registration fails, record a blocker and report it.

## Write Workflow

Writes are non-destructive and organization-scoped.

Before any write, require exact current-turn authorization or explicit approval after a dry-run/change plan.

Dry-run/change plan must include:
- Active organization scope.
- Target page/database/block IDs and titles when available.
- Root ID and current root title, including title mismatch warnings.
- Verification that every target is the scoped root or a verified descendant.
- Operation type and exact proposed inserted/updated content or properties.
- Database schema/property mapping if applicable.
- Impact, rollback/recovery notes, sensitivity risks, and skipped items.

Write procedure:
1. Determine active organization scope.
2. Verify every target under that organization's root through read-only parent/child traversal.
3. Retrieve current target state and database schema if needed.
4. Prepare dry-run/change plan.
5. Ask for explicit approval unless the exact edit is already authorized in the current turn.
6. Execute only the approved non-destructive operation.
7. Verify before/after at block/page/database-row level.
8. Report exact IDs changed and verification outcome.

Permitted writes after approval inside the active organization root:
- Append or update blocks.
- Create child pages.
- Retrieve database schema and create/update rows/pages when schema supports the requested properties.
- Update page properties for verified descendant pages/rows.

## Reports

For reports under an organization-scoped writable root:
1. Complete read-only source inventory first.
2. Apply `references/sensitive-handling.md`.
3. Load `references/report-template.md`.
4. Choose report mode:
   - General/quick report: required sections only.
   - Executive report: required + relevant conditional/optional sections.
   - Detailed report: methodology, source inventory, risks, appendix.
   - Data report: aggregate/de-identified tables and k-anonymity checks.
   - Chart report: chart-ready aggregate data, caveats, no raw sensitive data.
5. Every factual claim must link to safe source metadata.
6. Never include raw sensitive text, individual pay/tax/benefit/evaluation/grievance details, secrets, or private config.

Template extensions may add sections for the report being drafted, but must not weaken masking, provenance, or approval rules.

## MCP Transport

1. Detect whether a Notion MCP server is already connected.
2. If available, use it as-is. Do not reinstall, reconfigure, re-authenticate, or change settings unless explicitly asked.
3. If missing, make `@notionhq/notion-mcp-server` available through standard MCP configuration with token supplied only by protected secret or environment injection.
4. MCP setup never changes Notion permissions. Real read access remains the integration's current access; write authority remains this skill's organization-scoped gate.
5. If MCP/API setup fails, stop and report the blocker. Do not ask for plaintext tokens.

## Always Forbidden

- Change Notion sharing, publishing, permissions, members, groups, integration access, or access-control settings.
- Archive/delete pages, databases, rows, blocks, files, or comments.
- Broad page replacement, workspace-wide rewrite, or destructive cleanup.
- External publication or public link changes.
- Credential handling outside protected secret mechanisms.
- Raw sensitive HR data indexing or broad reposting into chat, memory, wiki, Workboard, reports, or logs.
- Cross-organization writes or writes outside the active organization root.
- Treating integration read access as write approval.

## Blockers

Stop and report a blocker for:
- Notion unauthorized, forbidden, not found, permission denied, or repeated rate limits.
- Active organization scope is unclear for a write.
- Target ancestry cannot be verified under the active organization root.
- Root title mismatch is not acknowledged in a first-write dry-run/change plan.
- Database schema is missing, ambiguous, or incompatible.
- A request would expose secrets or raw sensitive data.
- A request requires permission/share/publish/integration changes or destructive actions.
- Required write approval is missing.
- Daily wake-guard registration fails.

## Reporting Format

Read/search/index/update reports:
- Scope used.
- Objects read/searched by count and safe titles.
- Index candidates by count and domain tags.
- Sensitive-risk handling.
- Blockers and next approvals needed.

Write reports:
- Active organization scope.
- Exact target IDs changed.
- Operation performed.
- Before/after verification result.
- Skipped or blocked items.
- Remaining risk or follow-up.

## Non-Goals

This skill does not grant Notion permissions, manage OAuth apps, manage members/groups/sharing/publishing, store credentials, permit destructive actions, or permit writes outside the active organization root.
