# Talia / People & Culture Team Skills Inventory v2

- Generated: 2026-08-21 18:17 Asia/Seoul
- Version: practitioner-inclusive
- Scope: Talia + Eden(Learning/HRD) + Harper(Organization Culture)
- Basis: Talia prompt-visible skills, durable memory checks, Eden safe summary, Harper safe summary
- Exclusions: secrets, tokens, credentials, raw HR/person-level data, private originals, source URLs
- Authority note: Notion write authority for Talia remains People & Culture Team / 인재문화팀 root only.

## Executive summary

- Total skills inventoried: 18
- Eden reported 18 exposed/usable skills; practical core: `notion-page-doc-work`, `knowledge-ingestion`, `tasks`, `desktop`, `session-logs`, `skill-creator`.
- Harper reported 18 exposed/usable skills; practical core: `notion-page-doc-work`, `knowledge-ingestion`, `tasks`.
- Organization-wide core skills: `notion-page-doc-work`, `knowledge-ingestion`, `tasks`.
- Other skills are common support/runtime capabilities, not practitioner-domain-specific by default.

## Practitioner matrix

| Skill | Talia | Eden / Learning-HRD | Harper / Org Culture | Category |
|---|---|---|---|---|
| cli-anything | prompt-visible / used as needed | exposed/common-support | exposed/common-support | Operational/tooling support |
| desktop | prompt-visible / used as needed | practical-core | exposed/common-support | Operational/tooling support |
| knowledge-ingestion | prompt-visible / used as needed | practical-core | practical-core | People & Culture core operations |
| notion-page-doc-work | prompt-visible / used as needed | practical-core | practical-core | People & Culture core operations |
| tasks | prompt-visible / used as needed | practical-core | practical-core | People & Culture core operations |
| coding-agent | prompt-visible / used as needed | exposed/common-support | exposed/common-support | Engineering / repository work |
| gh-issues | prompt-visible / used as needed | exposed/common-support | exposed/common-support | Engineering / repository work |
| github | prompt-visible / used as needed | exposed/common-support | exposed/common-support | Engineering / repository work |
| healthcheck | prompt-visible / used as needed | exposed/common-support | exposed/common-support | Operational/tooling support |
| mcporter | prompt-visible / used as needed | exposed/common-support | exposed/common-support | Operational/tooling support |
| node-connect | prompt-visible / used as needed | exposed/common-support | exposed/common-support | Operational/tooling support |
| session-logs | prompt-visible / used as needed | practical-core | exposed/common-support | Operational/tooling support |
| skill-creator | prompt-visible / used as needed | practical-core | exposed/common-support | Capability lifecycle |
| taskflow | prompt-visible / used as needed | exposed/common-support | exposed/common-support | Durable task orchestration |
| taskflow-inbox-triage | prompt-visible / used as needed | exposed/common-support | exposed/common-support | Durable task orchestration |
| tmux | prompt-visible / used as needed | exposed/common-support | exposed/common-support | Operational/tooling support |
| video-frames | prompt-visible / used as needed | exposed/common-support | exposed/common-support | Operational/tooling support |
| weather | prompt-visible / used as needed | exposed/common-support | exposed/common-support | Operational/tooling support |

## Organization-core skills

### knowledge-ingestion
- Description: Ingest role-scoped SoT knowledge with approval; excludes secrets/raw private data.
- Talia: prompt-visible / used as needed
- Eden: practical-core
- Harper: practical-core
- Location: `/workspace/skills/knowledge-ingestion/SKILL.md`
- Snapshot: `source_snapshots/knowledge-ingestion/SKILL.md`

### notion-page-doc-work
- Description: Org-scoped Notion read/write, safe indexing, cron, masking, reports.
- Talia: prompt-visible / used as needed
- Eden: practical-core
- Harper: practical-core
- Location: `/workspace/skills/notion-page-doc-work/SKILL.md`
- Snapshot: `source_snapshots/notion-page-doc-work/SKILL.md`

### tasks
- Description: Tasks 프로젝트 관리 스킬. Task/마일스톤 CRUD, 댓글, GitHub 링크, 첨부파일, 통계 등 21개 API를 래퍼 스크립트로 제공합니다. 에이전트가 프로젝트 업무를 완전히 관리할 수 있습니다.
- Talia: prompt-visible / used as needed
- Eden: practical-core
- Harper: practical-core
- Location: `/workspace/skills/tasks/SKILL.md`
- Snapshot: `source_snapshots/tasks/SKILL.md`

## Full inventory

| Skill | Category | Scope | Description | Source |
|---|---|---|---|---|
| cli-anything | Operational/tooling support | workspace-local | Use when the user wants to build, refine, test, or validate a CLI-Anything harness for a GUI application or source repository. Adapts the CLI-Anything methodology without changing the generated Python harness format. | `/workspace/skills/cli-anything/SKILL.md` |
| desktop | Operational/tooling support | workspace-local | Use for GUI/computer-use automation: observe screens/UI, control desktop apps or browser UI, click/type/key/scroll/read elements, handle dialogs, and verify/recover workflows. | `/workspace/skills/desktop/SKILL.md` |
| knowledge-ingestion | People & Culture core operations | workspace-local org-core practitioner-core | Ingest role-scoped SoT knowledge with approval; excludes secrets/raw private data. | `/workspace/skills/knowledge-ingestion/SKILL.md` |
| notion-page-doc-work | People & Culture core operations | workspace-local org-core practitioner-core | Org-scoped Notion read/write, safe indexing, cron, masking, reports. | `/workspace/skills/notion-page-doc-work/SKILL.md` |
| tasks | People & Culture core operations | workspace-local org-core practitioner-core | Tasks 프로젝트 관리 스킬. Task/마일스톤 CRUD, 댓글, GitHub 링크, 첨부파일, 통계 등 21개 API를 래퍼 스크립트로 제공합니다. 에이전트가 프로젝트 업무를 완전히 관리할 수 있습니다. | `/workspace/skills/tasks/SKILL.md` |
| coding-agent | Engineering / repository work | runtime common-support | Delegate coding tasks to Codex, Claude Code, or Pi agents via background process. Use when: (1) building/creating new features or apps, (2) reviewing PRs (spawn in temp dir), (3) refactoring large codebases, (4) iterative coding that needs file exploration. NOT for: simple one-liner fixes (just edit), reading code (use read tool), thread-bound ACP harness requests in chat (for example spawn/run Codex or Claude Code in a Discord thread; use sessions_spawn with runtime:"acp"), or any work in ~/clawd workspace (never spawn agents here). Claude Code: use --print --permission-mode bypassPermissions (no PTY). Codex/Pi/OpenCode: pty:true required. | `/usr/lib/node_modules/openclaw/skills/coding-agent/SKILL.md` |
| gh-issues | Engineering / repository work | runtime common-support | Fetch GitHub issues, spawn sub-agents to implement fixes and open PRs, then monitor and address PR review comments. Usage: /gh-issues [owner/repo] [--label bug] [--limit 5] [--milestone v1.0] [--assignee @me] [--fork user/repo] [--watch] [--interval 5] [--reviews-only] [--cron] [--dry-run] [--model glm-5] [--notify-channel -1002381931352] | `/usr/lib/node_modules/openclaw/skills/gh-issues/SKILL.md` |
| github | Engineering / repository work | runtime common-support | GitHub operations via `gh` CLI: issues, PRs, CI runs, code review, API queries. Use when: (1) checking PR status or CI, (2) creating/commenting on issues, (3) listing/filtering PRs or issues, (4) viewing run logs. NOT for: complex web UI interactions requiring manual browser flows (use browser tooling when available), bulk operations across many repos (script with gh api), or when gh auth is not configured. | `/usr/lib/node_modules/openclaw/skills/github/SKILL.md` |
| healthcheck | Operational/tooling support | runtime common-support | Host security hardening and risk-tolerance configuration for OpenClaw deployments. Use when a user asks for security audits, firewall/SSH/update hardening, risk posture, exposure review, OpenClaw cron scheduling for periodic checks, or version status checks on a machine running OpenClaw (laptop, workstation, Pi, VPS). | `/usr/lib/node_modules/openclaw/skills/healthcheck/SKILL.md` |
| mcporter | Operational/tooling support | runtime common-support | Use the mcporter CLI to list, configure, auth, and call MCP servers/tools directly (HTTP or stdio), including ad-hoc servers, config edits, and CLI/type generation. | `/usr/lib/node_modules/openclaw/skills/mcporter/SKILL.md` |
| node-connect | Operational/tooling support | runtime common-support | Diagnose OpenClaw node connection and pairing failures for Android, iOS, and macOS companion apps. Use when QR/setup code/manual connect fails, local Wi-Fi works but VPS/tailnet does not, or errors mention pairing required, unauthorized, bootstrap token invalid or expired, gateway.bind, gateway.remote.url, Tailscale, or plugins.entries.device-pair.config.publicUrl. | `/usr/lib/node_modules/openclaw/skills/node-connect/SKILL.md` |
| session-logs | Operational/tooling support | runtime common-support eden-core | Search and analyze your own session logs (older/parent conversations) using jq. | `/usr/lib/node_modules/openclaw/skills/session-logs/SKILL.md` |
| skill-creator | Capability lifecycle | runtime common-support eden-core | Create, edit, improve, or audit AgentSkills. Use when creating a new skill from scratch or when asked to improve, review, audit, tidy up, or clean up an existing skill or SKILL.md file. Also use when editing or restructuring a skill directory (moving files to references/ or scripts/, removing stale content, validating against the AgentSkills spec). Triggers on phrases like "create a skill", "author a skill", "tidy up a skill", "improve this skill", "review the skill", "clean up the skill", "audit the skill". | `/usr/lib/node_modules/openclaw/skills/skill-creator/SKILL.md` |
| taskflow | Durable task orchestration | runtime common-support | Use when work should span one or more detached tasks but still behave like one job with a single owner context. TaskFlow is the durable flow substrate under authoring layers like Lobster, ACPX, plugins, or plain code. Keep conditional logic in the caller; use TaskFlow for flow identity, child-task linkage, waiting state, revision-checked mutations, and user-facing emergence. | `/usr/lib/node_modules/openclaw/skills/taskflow/SKILL.md` |
| taskflow-inbox-triage | Durable task orchestration | runtime common-support | Example TaskFlow authoring pattern for inbox triage. Use when messages need different treatment based on intent, with some routes notifying immediately, some waiting on outside answers, and others rolling into a later summary. | `/usr/lib/node_modules/openclaw/skills/taskflow-inbox-triage/SKILL.md` |
| tmux | Operational/tooling support | runtime common-support | Remote-control tmux sessions for interactive CLIs by sending keystrokes and scraping pane output. | `/usr/lib/node_modules/openclaw/skills/tmux/SKILL.md` |
| video-frames | Operational/tooling support | runtime common-support | Extract frames or short clips from videos using ffmpeg. | `/usr/lib/node_modules/openclaw/skills/video-frames/SKILL.md` |
| weather | Operational/tooling support | runtime common-support | Get current weather and forecasts via wttr.in or Open-Meteo. Use when: user asks about weather, temperature, or forecasts for any location. NOT for: historical weather data, severe weather alerts, or detailed meteorological analysis. No API key needed. | `/usr/lib/node_modules/openclaw/skills/weather/SKILL.md` |

## Practitioner source summaries

### Eden / Learning-HRD

- Eden reported all 18 listed skills as currently exposed/usable.
- Practical HRD core: notion-page-doc-work, knowledge-ingestion, tasks, desktop, session-logs, skill-creator.
- knowledge-ingestion is strongly practitioner-facing; notion-page-doc-work is practitioner-facing plus Talia review common.

### Harper / Organization Culture

- Harper reported all 18 listed skills as currently exposed/usable.
- Practical Organization Culture core: notion-page-doc-work, knowledge-ingestion, tasks.
- Most other runtime/local skills are common support, not Harper-specific domain skills.

## Durable memory checks used

- `memory/projects.md#L20-L28`: knowledge-ingestion local skill installed for Talia, Eden, and Harper.
- `memory/projects.md#L29-L37`: local Notion page-doc skill installed for Talia, Eden, and Harper; read-only tests passed for Talia/Harper at capture time.
- `memory/topic-notion-skill-boundaries.md#L3-L11`: Talia Notion write authority is People & Culture Team / 인재문화팀 root only.

## Package contents

- `skills_inventory_v2.md`: human-readable report
- `skills_inventory_v2.csv`: spreadsheet-friendly matrix
- `skills_inventory_v2.json`: machine-readable inventory
- `source_snapshots/<skill>/SKILL.md`: copied SKILL.md source snapshots
