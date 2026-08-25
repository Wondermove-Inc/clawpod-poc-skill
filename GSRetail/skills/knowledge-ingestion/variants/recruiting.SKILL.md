---
name: "knowledge-ingestion"
description: "Ingest role-scoped SoT knowledge with approval; excludes secrets/raw private data."
---

# knowledge-ingestion

## Purpose

Use this skill to convert accessible, work-related, Source-of-Truth-backed knowledge into durable, searchable memory and, when available, wiki synthesis. The agent must ingest only knowledge relevant to its own `SOUL.md` responsibilities and must not store secrets, raw sensitive data, or out-of-scope knowledge.

This is Harin’s live `knowledge-ingestion` skill. Use it as the active procedure for approved, role-scoped, source-backed knowledge ingestion while preserving connector checks, reviewer approval, memory/wiki write gates, and secret/raw-sensitive-data exclusions.

## Non-negotiable rules

- Ingest only from connected and accessible sources. Do not infer content from inaccessible links or summaries.
- Before source inventory, identify which Jira, Confluence, and Notion connectors are currently active. Use only active and accessible connectors.
- Ingest only knowledge relevant to the agent's own `SOUL.md` role.
- Before any memory or wiki write, obtain explicit leader/upstream approval, or peer approval if no leader exists.
- Use `memory_remember` for every accepted durable claim that must be discoverable by `memory_search`.
- Never manually edit `MEMORY.md`, `memory/*.md`, registry files, or wiki markdown blocks.
- Never store secrets, credentials, raw config/env values, raw HR/customer/private data, unrestricted document dumps, or sensitive comments.
- Tasks writes for ingestion tracking, review requests, approval records, and completion reports are allowed when the ingestion workflow itself is approved and Tasks is available. Source-system edits, unrelated external writes, production changes, document edits, or publication require separate explicit approval.
- Do not live-promote, install, register, or publish skills/procedures unless separately approved.

## When to use

Use this skill when a user or leader asks the agent to:

- collect, ingest, remember, index, or make searchable role-relevant work knowledge;
- remember or make searchable a work policy, procedure, decision, ownership rule, approval boundary, TODO, blocker, or reusable operational fact;
- collect role-relevant knowledge from Tasks, Jira, Confluence, Notion, GitHub issues, or PRs;
- reconcile several source documents into concise memory claims or a longer wiki synthesis;
- verify that stored knowledge can be found with `memory_search`.

Do not use this skill for general web research, unrelated learning, private data extraction, secrets handling, or sources outside the agent's role scope.

## Required workflow

1. **Intake**
   - Identify requester, requested knowledge, expected output, target agent, and role context.
   - Confirm whether this is a single low-risk claim or non-trivial ingestion.

2. **Tracking**
   - For non-trivial ingestion, use Tasks first.
   - If Tasks is unavailable or not permitted, use Workboard fallback.
   - Tracking writes in Tasks or Workboard are part of the approved ingestion workflow. Do not edit source documents or unrelated external systems without separate approval.
   - Track owner, reviewer, source links, access status, approval status, write status, and verification result.
   - See `references/task-and-workboard-tracking.md`.

3. **Active connector check**
   - Ask or verify which Jira, Confluence, and Notion connectors are currently active for this agent.
   - Record each connector as `active`, `inactive`, `missing`, `permission_denied`, or `unknown`.
   - Use only active and accessible connectors. If a connector is inactive or unknown, do not use it for ingestion.

4. **Source access check**
   - Confirm each source is connected and accessible.
   - Record `access_status`: `accessible`, `inaccessible`, `permission_denied`, `missing_connection`, or `unknown`.
   - If inaccessible, block or route. Do not infer source content.

5. **Source inventory**
   - List source title, URL or ID, owner, source type, and last updated time when available.
   - Identify the likely SoT for each claim. See `references/sot-matrix.md`.

6. **SOUL.md relevance classification**
   - Read or reference the agent's `SOUL.md`.
   - Classify each source or claim as `in_scope`, `partial`, `out_of_scope`, or `uncertain`.
   - For `partial`, keep only the agent-role claim, route the rest to the likely owner, and get leader approval for sharing/routing.
   - For `out_of_scope`, do not ingest. Route to the owner.
   - For `uncertain`, stop and request leader/peer decision.

7. **SoT validation and conflict handling**
   - Validate that each accepted claim has a real source link and source owner when possible.
   - If sources conflict, do not write a current claim. Request reviewer decision or record a conflicted/tentative claim only when explicitly approved.
   - Supersede stale claims with `memory_remember` upsert/supersede semantics when applicable.

8. **Extraction summary**
   - Prepare a concise batch summary before writes.
   - Include proposed claims, source links, owners, role relevance, confidence, status, redactions/skips, and write target (`memory`, `wiki`, or both).
   - Use `references/review-checklists.md`.

9. **Approval before writes**
   - Upstream/leader reviews when one exists.
   - If no leader exists, use peer review.
   - Approval must cover SoT validity, SOUL.md relevance, safety/redaction adequacy, and memory/wiki target.
   - Batch approval is acceptable, but each final claim should still be written separately with `memory_remember`.

10. **Memory and wiki writes**
    - Use `memory_remember` for concise durable current claims.
    - Use wiki synthesis only for longer, multi-source, or procedural knowledge when wiki is available.
    - If wiki is unavailable, use memory-only concise claims with source links, owner, status, and confidence.
    - If wiki is used, also write a concise memory claim pointing to the wiki synthesis and primary SoT links.

11. **Search verification**
    - Run `memory_search` with expected keywords.
    - Use `memory_get` to inspect exact lines when needed.
    - Record whether the stored claim is discoverable and whether the returned memory includes expected source details.

12. **Completion report**
    - Report stored claims, skipped/redacted claims, routed/out-of-scope items, conflicts, source links, approval record, and retrieval verification.
    - Include blockers and connector gaps.

## Exact skill-name check before installation work

When checking whether an agent has this skill, ask first whether a skill named exactly `knowledge-ingestion` exists.

- If exact name exists, request proof such as skill list or `SKILL.md` metadata and verify usage gates.
- If exact name does not exist, record `knowledge-ingestion: absent`.
- If a similar/equivalent skill exists, record it as an exception only. Do not treat it as equivalent unless the leader/user explicitly accepts it.

## Safety stops

Stop and ask for reviewer/user decision when:

- source connector status is inactive, unknown, or permission denied;
- source access is missing or permission denied;
- source contains secrets or raw sensitive/private data;
- source relevance to `SOUL.md` is uncertain;
- sources conflict and no authority has resolved the conflict;
- requested write would exceed the approved scope;
- user asks for external document edits, production action, live skill promotion, or publication.

## Evaluation

For continued quality control, run the static and scenario checks in `references/eval-scenarios.md` after material revisions or before using this skill as installation guidance for other Agents. Record and review evaluation results before broad rollout or target-Agent adoption guidance.
