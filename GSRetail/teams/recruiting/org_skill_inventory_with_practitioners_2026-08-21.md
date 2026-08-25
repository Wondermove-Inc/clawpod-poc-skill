# Recruiting Team 조직 사용 스킬 인벤토리 (실무자 포함)

- 생성일: 2026-08-21 18:14 Asia/Seoul
- 조직: Recruiting Team / 채용팀
- 범위: 현재 Hunter 세션에 노출된 사용 가능 스킬 + June/Carter 실무자 역할별 사용 매핑
- 포함: 스킬 목록, 역할별 사용 매트릭스, 각 스킬의 `SKILL.md` 사본
- 제외: 비밀값, 토큰, 후보자/급여/개인 원자료, Notion write payload, 전체 비노출 설치 카탈로그

## 역할별 사용 요약

### Hunter / Recruiting Team Lead
- 주요 스킬: `tasks`, `notion-page-doc-work`, `knowledge-ingestion`, `skill-creator`, `taskflow`, `coding-agent`, `session-logs`
- 상황별 스킬: `desktop`, `github`, `gh-issues`, `mcporter`, `healthcheck`, `cli-anything`, `tmux`, `node-connect`, `video-frames`, `weather`, `taskflow-inbox-triage`
- 실무 사용: 팀 과제 분배·조율, 산출물 검토·통합, CHO 보고, Notion/Tasks 기반 추적, 반복 절차 개선

### June / Early-Career Recruiting Specialist
- 주요 스킬: `tasks`, `notion-page-doc-work`, `knowledge-ingestion`
- 상황별 스킬: `desktop`, `session-logs`, `taskflow`, `video-frames`, `weather`
- 실무 사용: 신입/캠퍼스/인턴 채용 실무 자료 정리, 승인된 Notion/Tasks 업데이트, 근거 기반 실무 산출물 작성

### Carter / Experienced Recruiting Specialist
- 주요 스킬: `tasks`, `notion-page-doc-work`, `knowledge-ingestion`
- 상황별 스킬: `desktop`, `session-logs`, `taskflow`, `github`, `video-frames`, `weather`
- 실무 사용: 경력/전문직 채용 실무 자료 정리, 후보군/직무시장 자료 기반 산출물, 승인된 Notion/Tasks 업데이트

## 스킬 목록

| Skill | Category | Source | Roles | Included Copy | Description |
|---|---|---|---|---|---|
| `cli-anything` | CLI Harness / GUI harness | workspace | Hunter / Recruiting Team Lead (situational) | True | Use when the user wants to build, refine, test, or validate a CLI-Anything harness for a GUI application or source repository. Adapts the CLI-Anything methodology without changing the generated Python harness format. |
| `desktop` | GUI / Browser automation | workspace | Hunter / Recruiting Team Lead (situational); June / Early-Career Recruiting Specialist (situational); Carter / Experienced Recruiting Specialist (situational) | True | Use for GUI/computer-use automation: observe screens/UI, control desktop apps or browser UI, click/type/key/scroll/read elements, handle dialogs, and verify/recover workflows. |
| `knowledge-ingestion` | Knowledge / Source-of-truth ingestion | workspace | Hunter / Recruiting Team Lead (primary); June / Early-Career Recruiting Specialist (primary); Carter / Experienced Recruiting Specialist (primary) | True | Ingest role-scoped SoT knowledge with approval; excludes secrets/raw private data. |
| `notion-page-doc-work` | Notion / Documents / Safe indexing | workspace | Hunter / Recruiting Team Lead (primary); June / Early-Career Recruiting Specialist (primary); Carter / Experienced Recruiting Specialist (primary) | True | Org-scoped Notion read/write, safe indexing, cron, masking, reports. |
| `tasks` | Project task management | workspace | Hunter / Recruiting Team Lead (primary); June / Early-Career Recruiting Specialist (primary); Carter / Experienced Recruiting Specialist (primary) | True | Tasks 프로젝트 관리 스킬. Task/마일스톤 CRUD, 댓글, GitHub 링크, 첨부파일, 통계 등 21개 API를 래퍼 스크립트로 제공합니다. 에이전트가 프로젝트 업무를 완전히 관리할 수 있습니다. |
| `coding-agent` | Coding delegation | openclaw | Hunter / Recruiting Team Lead (primary) | True | 'Delegate coding tasks to Codex, Claude Code, or Pi agents via background process. Use when: (1) building/creating new features or apps, (2) reviewing PRs (spawn in temp dir), (3) refactoring large codebases, (4) iterative coding that needs file exploration. NOT for: simple one-liner fixes (just edit), reading code (use read tool), thread-bound ACP harness requests in chat (for example spawn/run Codex or Claude Code in a Discord thread; use sessions_spawn with runtime:"acp"), or any work in ~/clawd workspace (never spawn agents here). Claude Code: use --print --permission-mode bypassPermissions (no PTY). Codex/Pi/OpenCode: pty:true required.' |
| `gh-issues` | GitHub issue automation | openclaw | Hunter / Recruiting Team Lead (situational) | True | Fetch GitHub issues, spawn sub-agents to implement fixes and open PRs, then monitor and address PR review comments. Usage: /gh-issues [owner/repo] [--label bug] [--limit 5] [--milestone v1.0] [--assignee @me] [--fork user/repo] [--watch] [--interval 5] [--reviews-only] [--cron] [--dry-run] [--model glm-5] [--notify-channel -1002381931352] |
| `github` | GitHub operations | openclaw | Hunter / Recruiting Team Lead (situational); Carter / Experienced Recruiting Specialist (situational) | True | GitHub operations via `gh` CLI: issues, PRs, CI runs, code review, API queries. Use when: (1) checking PR status or CI, (2) creating/commenting on issues, (3) listing/filtering PRs or issues, (4) viewing run logs. NOT for: complex web UI interactions requiring manual browser flows (use browser tooling when available), bulk operations across many repos (script with gh api), or when gh auth is not configured. |
| `healthcheck` | Host security / hardening | openclaw | Hunter / Recruiting Team Lead (situational) | True | Host security hardening and risk-tolerance configuration for OpenClaw deployments. Use when a user asks for security audits, firewall/SSH/update hardening, risk posture, exposure review, OpenClaw cron scheduling for periodic checks, or version status checks on a machine running OpenClaw (laptop, workstation, Pi, VPS). |
| `mcporter` | MCP tooling | openclaw | Hunter / Recruiting Team Lead (situational) | True | Use the mcporter CLI to list, configure, auth, and call MCP servers/tools directly (HTTP or stdio), including ad-hoc servers, config edits, and CLI/type generation. |
| `node-connect` | Device/node pairing | openclaw | Hunter / Recruiting Team Lead (situational) | True | Diagnose OpenClaw node connection and pairing failures for Android, iOS, and macOS companion apps. Use when QR/setup code/manual connect fails, local Wi-Fi works but VPS/tailnet does not, or errors mention pairing required, unauthorized, bootstrap token invalid or expired, gateway.bind, gateway.remote.url, Tailscale, or plugins.entries.device-pair.config.publicUrl. |
| `session-logs` | Session audit | openclaw | Hunter / Recruiting Team Lead (primary); June / Early-Career Recruiting Specialist (situational); Carter / Experienced Recruiting Specialist (situational) | True | Search and analyze your own session logs (older/parent conversations) using jq. |
| `skill-creator` | Skill lifecycle | openclaw | Hunter / Recruiting Team Lead (primary) | True | Create, edit, improve, or audit AgentSkills. Use when creating a new skill from scratch or when asked to improve, review, audit, tidy up, or clean up an existing skill or SKILL.md file. Also use when editing or restructuring a skill directory (moving files to references/ or scripts/, removing stale content, validating against the AgentSkills spec). Triggers on phrases like "create a skill", "author a skill", "tidy up a skill", "improve this skill", "review the skill", "clean up the skill", "audit the skill". |
| `taskflow` | Durable workflow | openclaw | Hunter / Recruiting Team Lead (primary); June / Early-Career Recruiting Specialist (situational); Carter / Experienced Recruiting Specialist (situational) | True | Use when work should span one or more detached tasks but still behave like one job with a single owner context. TaskFlow is the durable flow substrate under authoring layers like Lobster, ACPX, plugins, or plain code. Keep conditional logic in the caller; use TaskFlow for flow identity, child-task linkage, waiting state, revision-checked mutations, and user-facing emergence. |
| `taskflow-inbox-triage` | Workflow triage pattern | openclaw | Hunter / Recruiting Team Lead (situational) | True | Example TaskFlow authoring pattern for inbox triage. Use when messages need different treatment based on intent, with some routes notifying immediately, some waiting on outside answers, and others rolling into a later summary. |
| `tmux` | Terminal/tmux control | openclaw | Hunter / Recruiting Team Lead (situational) | True | Remote-control tmux sessions for interactive CLIs by sending keystrokes and scraping pane output. |
| `video-frames` | Media frame extraction | openclaw | Hunter / Recruiting Team Lead (situational); June / Early-Career Recruiting Specialist (situational); Carter / Experienced Recruiting Specialist (situational) | True | Extract frames or short clips from videos using ffmpeg. |
| `weather` | Weather | openclaw | Hunter / Recruiting Team Lead (situational); June / Early-Career Recruiting Specialist (situational); Carter / Experienced Recruiting Specialist (situational) | True | Get current weather and forecasts via wttr.in or Open-Meteo. Use when: user asks about weather, temperature, or forecasts for any location. NOT for: historical weather data, severe weather alerts, or detailed meteorological analysis. No API key needed. |

## 안전 기준

- HR/채용 민감정보와 사람 단위 원자료는 패키지에 넣지 않았습니다.
- 각 스킬은 실제 실행 시 조직 역할 범위, 승인 경계, 마스킹 기준을 우선 적용합니다.
- 실무자 매핑은 현재 조직 문서상 June(신입/캠퍼스)과 Carter(경력/전문직)의 역할 범위에 따른 사용 매핑입니다.
