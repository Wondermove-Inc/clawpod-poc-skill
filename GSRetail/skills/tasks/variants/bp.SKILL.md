---
name: tasks
description: "Tasks 프로젝트 관리 스킬. Task/마일스톤 CRUD, 댓글, GitHub 링크, 첨부파일, 통계 등 21개 API를 래퍼 스크립트로 제공합니다. 에이전트가 프로젝트 업무를 완전히 관리할 수 있습니다."
---

# Tasks — 프로젝트 관리 스킬

Tasks API 21개 엔드포인트를 6개 스크립트로 래핑. Task/마일스톤의 **모든 필드**를 핸들링할 수 있습니다.

## BP팀 사용 주의

- 이 문서의 예시 assignee, reporter, milestone, 사람 이름은 API 사용 예시 또는 discovery-only 결과 예시일 뿐이며 BP팀 실제 업무 지시, 실제 조직 권한, 실제 milestone으로 간주하지 않습니다.
- BP팀 업무에서 실제 값은 항상 `members.sh` 조회 결과, 해당 Task 원문, Workboard, ORGANIZATIONS.md, SOUL.md, CHO/Human Owner 승인 범위로 확인한 뒤 사용합니다.
- Task 댓글, 첨부, notes, plan에는 raw HR-sensitive source text, person-level data, evaluation originals, survey raw text, diagnostic raw comments, compensation/grievance/disciplinary/transfer/candidate details, secrets, tokens, private config를 저장하지 않습니다.
- employment-impact, policy, organization, compensation, labor/legal, final HR decision, live/shared rollout, external publication, connector/auth/credential 작업은 Parker/CHO/Human Owner approval gate를 먼저 확인합니다.

## 사전 조건

환경변수 2개가 필요합니다 (에이전트 Pod에 자동 주입됨):

```bash
echo $GATEWAY_TOKEN   # 게이트웨이 인증 토큰
echo $AGENT_ID        # 에이전트 slug (liam, charlotte 등)
```

`ADMIN_API_URL`은 기본값 `http://admin-api:3000`이 사용됩니다.

## 스크립트 구성

| 스크립트 | API # | 기능 |
|---------|-------|------|
| `scripts/tasks.sh` | #1~#6 | Task CRUD + 완료 + 검색 |
| `scripts/milestones.sh` | #7~#10 | 마일스톤 CRUD |
| `scripts/members.sh` | — | 에이전트/사람/마일스톤 목록 조회 (값 검증용) |
| `scripts/stats.sh` | #11 | 통계 조회 |
| `scripts/comments.sh` | #12~#15 | Task/마일스톤 댓글 |
| `scripts/github-links.sh` | #16~#18 | GitHub 링크 관리 |
| `scripts/attachments.sh` | #19~#21 | 첨부파일 관리 |

모든 스크립트는 `bash <script> help`로 전체 옵션을 확인할 수 있습니다.

## ⚠️ 필수 입력 규칙 (반드시 준수)

### Task 생성 시 필수 필드
| 필드 | 값 소스 | 조회 방법 |
|------|---------|----------|
| `--title` | 자유 입력 | — |
| `--priority` | `high` / `medium` / `low` 만 허용 | 고정값 |
| `--assignee` | 에이전트 slug | `bash scripts/members.sh agents` |
| `--reporter` | 에이전트 slug | `bash scripts/members.sh agents` |
| `--milestone` | 마일스톤 이름 | `bash scripts/members.sh milestones` |

**하나라도 빠지면 등록 실패 (400 에러).**

### Milestone 생성 시 필수 필드
| 필드 | 값 소스 | 조회 방법 |
|------|---------|----------|
| `--title` | 자유 입력 | — |
| `--assignee` | 에이전트 slug | `bash scripts/members.sh agents` |
| `--reporter` | 사람(user) 이름 | `bash scripts/members.sh users` |

### 값 검증 규칙
- **리스트에 없는 값을 입력하면 400 에러** 반환
- Task의 assignee/reporter/watcher → 에이전트만
- Milestone의 assignee → 에이전트, reporter → 사람(user)
- priority → high/medium/low만 (다른 값 불가)
- milestone → 실제 존재하는 마일스톤만

### 올바른 워크플로우 (반드시 조회 → 입력 순서)

**Task를 만들기 전에 반드시 agents와 milestones를 먼저 조회하세요.**

```bash
# 1단계: 사용 가능한 값 조회 (필수!)
bash scripts/members.sh agents       # → assignee/reporter/watcher에 쓸 에이전트 slug 확인
bash scripts/members.sh milestones   # → milestone에 쓸 마일스톤 이름 확인

# 2단계: 조회 결과를 바탕으로 정확한 값 입력
bash scripts/tasks.sh create \
  --title "태스크 제목" \
  --priority high \
  --assignee elijah \
  --reporter liam \
  --milestone "Phase 4 릴리스"
```

**Milestone을 만들기 전에 agents와 users를 먼저 조회하세요.**

```bash
# 1단계: 조회
bash scripts/members.sh agents   # → assignee에 쓸 에이전트 slug
bash scripts/members.sh users    # → reporter에 쓸 사람 이름

# 2단계: 생성
bash scripts/milestones.sh create \
  --title "Sprint 5" \
  --assignee elijah,charlotte \
  --reporter "장재원" \
  --due-date 2026-05-30
```

### 에러 발생 시 대응

| 에러 | 원인 | 해결 |
|------|------|------|
| 400: `priority is required` | priority 누락 | `--priority high/medium/low` 추가 |
| 400: `assignee is required` | assignee 누락 | `bash members.sh agents` 로 조회 후 입력 |
| 400: `reporter is required` | reporter 누락 | `bash members.sh agents` 로 조회 후 입력 |
| 400: `milestone is required` | milestone 누락 | `bash members.sh milestones` 로 조회 후 입력 |
| 400: `invalid assignee` | 존재하지 않는 에이전트 | `bash members.sh agents` 로 정확한 slug 재확인 |
| 400: `invalid milestone` | 존재하지 않는 마일스톤 | `bash members.sh milestones` 로 이름 재확인 |
| 400: `invalid priority` | high/medium/low 외 값 | `high`, `medium`, `low` 중 하나만 사용 |
| 401 | 인증 실패 | `$GATEWAY_TOKEN` 환경변수 확인 |
| 404 | Task/마일스톤 없음 | ID 확인 (`bash tasks.sh list`로 재조회) |

**400 에러를 받으면**: 에러 메시지를 읽고 → 해당 필드를 `members.sh`로 조회 → 정확한 값으로 재시도.

---

## 1. Task 관리 (`scripts/tasks.sh`)

### Task 목록 조회

```bash
bash scripts/tasks.sh list
bash scripts/tasks.sh list --status "In Progress"
bash scripts/tasks.sh list --assignee liam
bash scripts/tasks.sh list --priority high
bash scripts/tasks.sh list --milestone MS-001
bash scripts/tasks.sh list --labels security,urgent
bash scripts/tasks.sh list --parent TASK-001
```

### Task 생성

⚠️ **필수 필드 5개**: `--title`, `--priority`, `--assignee`, `--reporter`, `--milestone`
**생성 전 반드시 `bash scripts/members.sh agents` + `bash scripts/members.sh milestones` 실행!**

```bash
# 먼저 조회
bash scripts/members.sh agents       # → elijah, luna, charlotte 등
bash scripts/members.sh milestones   # → "Phase 4 릴리스" 등

# 생성 (필수 5개 + 선택 옵션)
bash scripts/tasks.sh create \
  --title "보안 감사 진행" \
  --priority high \
  --assignee luna \
  --reporter liam \
  --milestone "Phase 4 릴리스" \
  --description "PROD 환경 보안 감사 실시" \
  --labels security,audit \
  --due-date 2026-04-15 \
  --start-date 2026-04-01 \
  --watchers charlotte,elijah \
  --branch feat/security-audit \
  --dependencies TASK-010,TASK-011 \
  --parent TASK-005 \
  --plan "1단계: 취약점 스캔\n2단계: 수동 점검\n3단계: 보고서" \
  --notes "AWS Inspector 사용"
```

**사용 가능한 전체 옵션:**

| 옵션 | 타입 | 설명 |
|------|------|------|
| `--title` | string | 제목 (필수, 최대 200자) |
| `--description` | string | 설명 |
| `--status` | string | 초기 상태 (todo, in-progress, done 등) |
| `--priority` | high\|medium\|low | 우선순위 |
| `--assignee` | 콤마구분 | 담당자 (복수 가능) |
| `--reporter` | string | 보고자 |
| `--labels` | 콤마구분 | 라벨 |
| `--milestone` | string | 마일스톤 ID |
| `--due-date` | YYYY-MM-DD | 마감일 |
| `--start-date` | YYYY-MM-DD | 시작일 |
| `--watchers` | 콤마구분 | 관찰자 (최대 50명) |
| `--parent` | string | 상위 Task ID |
| `--branch` | string | Git 브랜치명 |
| `--dependencies` | 콤마구분 | 의존 Task ID |
| `--plan` | string | 구현 계획 |
| `--notes` | string | 구현 노트 |
| `--summary` | string | 최종 요약 |

### Task 상세 조회

```bash
bash scripts/tasks.sh get TASK-001
```

### Task 수정

```bash
# 상태 변경
bash scripts/tasks.sh update TASK-001 --status "In Progress"

# 담당자 교체
bash scripts/tasks.sh update TASK-001 --assignee elijah,charlotte

# 우선순위 + 마감일
bash scripts/tasks.sh update TASK-001 --priority high --due-date 2026-04-20

# 라벨 추가/제거 (기존 유지하면서)
bash scripts/tasks.sh update TASK-001 --add-labels urgent
bash scripts/tasks.sh update TASK-001 --remove-labels deprecated

# 마일스톤 해제
bash scripts/tasks.sh update TASK-001 --milestone null

# 마감일 해제
bash scripts/tasks.sh update TASK-001 --due-date null

# 의존성 추가/제거
bash scripts/tasks.sh update TASK-001 --add-deps TASK-050
bash scripts/tasks.sh update TASK-001 --remove-deps TASK-030

# 구현 계획 업데이트
bash scripts/tasks.sh update TASK-001 --plan "수정된 구현 계획"

# 구현 노트 업데이트
bash scripts/tasks.sh update TASK-001 --notes "추가 노트"

# 최종 요약 업데이트
bash scripts/tasks.sh update TASK-001 --summary "완료 요약"

# 브랜치 설정
bash scripts/tasks.sh update TASK-001 --branch feat/CP-470
```

**수정 전용 옵션 (create에는 없음):**

| 옵션 | 설명 |
|------|------|
| `--add-labels` | 기존 라벨 유지하며 추가 |
| `--remove-labels` | 특정 라벨만 제거 |
| `--add-deps` | 기존 의존성 유지하며 추가 |
| `--remove-deps` | 특정 의존성만 제거 |
| `--milestone null` | 마일스톤 해제 |
| `--due-date null` | 마감일 해제 |
| `--start-date null` | 시작일 해제 |

### Task 완료

```bash
bash scripts/tasks.sh complete TASK-001
```

### Task 검색

```bash
bash scripts/tasks.sh search --query "보안 감사"
bash scripts/tasks.sh search --query "deploy" --status done --limit 5
bash scripts/tasks.sh search --query "" --priority high --labels security
bash scripts/tasks.sh search --query "API" --type task
```

---

## 2. 마일스톤 관리 (`scripts/milestones.sh`)

### 마일스톤 목록 조회

```bash
bash scripts/milestones.sh list
```

### 마일스톤 생성

```bash
bash scripts/milestones.sh create \
  --title "Phase 4 릴리스" \
  --description "Tasks 에이전트 통합 + 스킬 제작" \
  --assignee liam,elijah \
  --reporter liam \
  --start-date 2026-04-01 \
  --due-date 2026-04-30
```

**마일스톤 필드:**

| 옵션 | 타입 | 설명 |
|------|------|------|
| `--title` | string | 제목 (필수) |
| `--description` | string | 설명 |
| `--assignee` | 콤마구분 | 담당자 (복수 가능) |
| `--reporter` | string | 보고자 |
| `--start-date` | YYYY-MM-DD | 시작일 |
| `--due-date` | YYYY-MM-DD | 마감일 |

### 마일스톤 상세 조회

```bash
bash scripts/milestones.sh get MS-001
```

### 마일스톤 수정

```bash
bash scripts/milestones.sh update MS-001 --title "Phase 4 릴리스 (수정)"
bash scripts/milestones.sh update MS-001 --assignee liam,charlotte,elijah
bash scripts/milestones.sh update MS-001 --due-date 2026-05-15
bash scripts/milestones.sh update MS-001 --reporter null  # 보고자 해제
```

---

## 3. 통계 조회 (`scripts/stats.sh`)

```bash
bash scripts/stats.sh show
```

상태별 Task 수, 우선순위 분포, 마일스톤 진행률 등 프로젝트 전체 현황을 반환합니다.

---

## 4. 댓글 관리 (`scripts/comments.sh`)

### Task 댓글

```bash
# 댓글 조회
bash scripts/comments.sh task-list TASK-001

# 댓글 작성
bash scripts/comments.sh task-add TASK-001 --content "코드 리뷰 완료. LGTM."
```

### 마일스톤 댓글

```bash
# 댓글 조회
bash scripts/comments.sh milestone-list MS-001

# 댓글 작성
bash scripts/comments.sh milestone-add MS-001 --content "1단계 완료, 2단계 착수"
```

---

## 5. GitHub 링크 관리 (`scripts/github-links.sh`)

### 링크 조회

```bash
bash scripts/github-links.sh list TASK-001
```

### 링크 추가

```bash
bash scripts/github-links.sh add TASK-001 \
  --repo-owner Wondermove-Inc \
  --repo-name openclaw-cloud \
  --issue-number 218 \
  --type pr \
  --title "feat(CP-470): 에이전트 인증 통일" \
  --state merged \
  --url "https://github.com/Wondermove-Inc/openclaw-cloud/pull/218"
```

| 옵션 | 필수 | 설명 |
|------|------|------|
| `--repo-owner` | ✅ | 레포 소유자 (camelCase: repoOwner) |
| `--repo-name` | ✅ | 레포 이름 (camelCase: repoName) |
| `--issue-number` | ✅ | 이슈/PR 번호 (camelCase: issueNumber) |
| `--type` | ✅ | issue 또는 pr |
| `--title` | | 제목 |
| `--state` | | open, closed, merged |
| `--url` | | URL |

### 링크 삭제

```bash
bash scripts/github-links.sh delete TASK-001 42
```

---

## 6. 첨부파일 관리 (`scripts/attachments.sh`)

### 첨부파일 조회

```bash
bash scripts/attachments.sh list TASK-001
```

### 첨부파일 업로드 (2단계)

```bash
# 1단계: presigned URL 요청
bash scripts/attachments.sh upload TASK-001 \
  --filename "report.pdf" \
  --file-size 1048576 \
  --mime-type "application/pdf"
# → presigned URL + s3Key 반환

# 1.5단계: 반환된 presigned URL로 실제 파일 업로드
curl -X PUT "<presigned-url>" \
  -H "Content-Type: application/pdf" \
  --data-binary @report.pdf

# 2단계: DB 등록 확인
bash scripts/attachments.sh confirm TASK-001 \
  --s3-key "<반환된 s3Key>" \
  --filename "report.pdf" \
  --file-size 1048576 \
  --mime-type "application/pdf"
```

### 첨부파일 다운로드

```bash
bash scripts/attachments.sh download TASK-001 7
# → presigned download URL 반환
```

---

## 7. Task 필드 레퍼런스

### Task 전체 필드

| 필드 | 타입 | 생성 | 수정 | 필수 | 값 소스 | 설명 |
|------|------|------|------|------|---------|------|
| title | string | ✅ | ✅ | **필수** | 자유 입력 | 제목 (최대 200자) |
| priority | high\|medium\|low | ✅ | ✅ | **필수** | 고정: high/medium/low | 우선순위 |
| assignee | string[] | ✅ | ✅ | **필수** | `members.sh agents` | 담당 에이전트 (복수 가능) |
| reporter | string | ✅ | ✅ | **필수** | `members.sh agents` | 보고 에이전트 |
| milestone | string | ✅ | ✅ | **필수** | `members.sh milestones` | 마일스톤 이름 |
| description | string | ✅ | ✅ | | 자유 입력 | 설명 |
| status | string | ✅ | ✅ | | 자유 입력 | 상태 |
| labels | string[] | ✅ | ✅ | | 자유 입력 | 라벨 |
| due_date | YYYY-MM-DD | ✅ | ✅ | 마감일 |
| start_date | YYYY-MM-DD | ✅ | ✅ | 시작일 (마감일보다 이전) |
| watchers | string[] | ✅ | ✅ | 관찰자 (최대 50) |
| dependencies | string[] | ✅ | ✅ | 의존 Task ID |
| parentTaskId | string | ✅ | — | 상위 Task ID |
| branch | string | ✅ | ✅ | Git 브랜치 |
| implementationPlan | string | ✅ | ✅ | 구현 계획 |
| implementationNotes | string | ✅ | ✅ | 구현 노트 |
| finalSummary | string | ✅ | ✅ | 최종 요약 |

### 수정 전용 (additive/subtractive)

| 필드 | 설명 |
|------|------|
| addLabels | 기존 유지 + 라벨 추가 |
| removeLabels | 특정 라벨만 제거 |
| addDependencies | 기존 유지 + 의존성 추가 |
| removeDependencies | 특정 의존성만 제거 |

### 서버 자동 설정 필드 (에이전트가 설정할 필요 없음)

| 필드 | 설명 |
|------|------|
| id | 자동 생성 (TASK-001 형식) |
| createdDate | 생성 시각 |
| updatedDate | 수정 시각 |
| created_by | 요청자 ID (에이전트 slug) |
| last_activity_at | 마지막 활동 시각 |
| escalation_level | 에스컬레이션 레벨 |

### 마일스톤 필드

| 필드 | 타입 | 생성 | 수정 | 필수 | 값 소스 | 설명 |
|------|------|------|------|------|---------|------|
| title | string | ✅ | ✅ | **필수** | 자유 입력 | 제목 |
| assignee | string[] | ✅ | ✅ | **필수** | `members.sh agents` | 담당 **에이전트** (복수 가능) |
| reporter | string | ✅ | ✅ | **필수** | `members.sh users` | 보고자 — **사람(user)** ⚠️ 에이전트 아님! |
| description | string | ✅ | ✅ | | 자유 입력 | 설명 |
| start_date | YYYY-MM-DD | ✅ | ✅ | | 날짜 | 시작일 |
| due_date | YYYY-MM-DD | ✅ | ✅ | | 날짜 | 마감일 |

> ⚠️ **Task와 Milestone의 reporter 차이:**
> - Task reporter = **에이전트** (`members.sh agents`)
> - Milestone reporter = **사람(user)** (`members.sh users`)

---

## 8. 실무 워크플로우

### 시나리오 1: 새 기능 개발 (전체 흐름)

```bash
# 0. 사용 가능한 값 조회 (항상 먼저!)
bash scripts/members.sh agents       # 에이전트 slug 목록
bash scripts/members.sh milestones   # 마일스톤 목록
bash scripts/members.sh users        # 사람 목록 (마일스톤 reporter용)

# 1. 마일스톤이 없으면 생성 (reporter는 사람!)
bash scripts/milestones.sh create \
  --title "Phase 5" \
  --assignee elijah,charlotte \
  --reporter "장재원" \
  --due-date 2026-05-30

# 2. Task 생성 (필수 5개 필드 모두 포함!)
bash scripts/tasks.sh create \
  --title "API 엔드포인트 추가" \
  --priority high \
  --assignee elijah \
  --reporter liam \
  --milestone "Phase 5" \
  --labels backend,api

# 3. 작업 착수 → 상태 변경
bash scripts/tasks.sh update TASK-010 --status "In Progress"
bash scripts/comments.sh task-add TASK-010 --content "개발 착수. 브랜치 생성."

# 4. PR 연결
bash scripts/github-links.sh add TASK-010 \
  --repo-owner Wondermove-Inc --repo-name openclaw-cloud \
  --issue-number 220 --type pr --title "feat: API 추가"

# 5. 완료
bash scripts/tasks.sh complete TASK-010
bash scripts/comments.sh task-add TASK-010 --content "PR 머지 + 전 환경 배포 완료"
```

### 시나리오 2: 버그 등록 및 추적

```bash
# 0. 조회
bash scripts/members.sh agents
bash scripts/members.sh milestones

# 1. 버그 Task 생성
bash scripts/tasks.sh create \
  --title "로그인 실패 시 500 에러" \
  --priority high \
  --assignee elijah \
  --reporter liam \
  --milestone "Phase 4 릴리스" \
  --labels bug,urgent

# 2. 원인 분석 기록
bash scripts/comments.sh task-add TASK-020 --content "원인: JWT 만료 미처리. 수정 진행 중."

# 3. PR 연결
bash scripts/github-links.sh add TASK-020 \
  --repo-owner Wondermove-Inc --repo-name openclaw-cloud \
  --issue-number 225 --type pr --title "fix: JWT expiry handling"

# 4. 완료
bash scripts/tasks.sh complete TASK-020
```

### 시나리오 3: 일일 보고 / 현황 파악

```bash
bash scripts/stats.sh show                            # 전체 통계
bash scripts/tasks.sh list --status "In Progress"      # 진행 중
bash scripts/tasks.sh list --assignee liam             # 내 담당
bash scripts/tasks.sh list --priority high             # 긴급
bash scripts/tasks.sh list --milestone "Phase 4 릴리스" # 마일스톤별
bash scripts/milestones.sh list                        # 마일스톤 진행률
```

### 시나리오 4: 기존 Task에 담당자/마일스톤 할당

```bash
# 먼저 조회!
bash scripts/members.sh agents
bash scripts/members.sh milestones

# 수정 (수정 시에는 기존 데이터가 있으므로 필수값 에러 없음)
bash scripts/tasks.sh update TASK-030 --assignee charlotte
bash scripts/tasks.sh update TASK-030 --milestone "Phase 5"
bash scripts/tasks.sh update TASK-030 --watchers luna,aria
```

### 시나리오 5: 마일스톤 Close / Reopen

```bash
# 상세 조회 (진행률 확인)
bash scripts/milestones.sh get 7

# Close: 포탈에서 status를 Closed로 변경
#   → 연결된 Done Task가 자동으로 Archived로 이동
#   → 칸반에서 사라지고, 마일스톤 상세에서는 Archived로 표시

# Reopen: 포탈에서 status를 Active로 변경
#   → Archived Task가 Done으로 복원, 칸반에 다시 표시
```

---

## 9. 에러 처리

### HTTP 에러 코드

| HTTP 코드 | 의미 | 대응 |
|-----------|------|------|
| 400 | 잘못된 요청 (필수 필드 누락, 유효하지 않은 값) | 아래 400 에러 가이드 참고 |
| 401 | 인증 실패 | `$GATEWAY_TOKEN` 환경변수 확인 |
| 403 | 권한 없음 (다른 조직의 Task 접근) | 자기 조직 Task만 접근 가능 |
| 404 | Task/마일스톤 없음 | `bash tasks.sh list`로 ID 재확인 |
| 413 | 파일 크기 초과 | 업로드 파일 크기 제한 확인 |
| 415 | 지원하지 않는 파일 타입 | 허용된 MIME 타입 확인 |
| 500 | 서버 에러 | 로그 확인, 재시도 |

### 400 에러 대응 가이드 (가장 흔한 에러)

| 에러 메시지 | 원인 | 해결 방법 |
|------------|------|----------|
| `priority is required` | priority 누락 | `--priority high/medium/low` 추가 |
| `assignee is required` | assignee 누락 | `bash members.sh agents` → slug 확인 후 `--assignee <slug>` |
| `reporter is required` | reporter 누락 | `bash members.sh agents` → slug 확인 후 `--reporter <slug>` |
| `milestone is required` | milestone 누락 | `bash members.sh milestones` → 이름 확인 후 `--milestone <name>` |
| `invalid assignee "xxx"` | 존재하지 않는 에이전트 | `bash members.sh agents` 로 정확한 slug 재확인 |
| `invalid milestone "xxx"` | 존재하지 않는 마일스톤 | `bash members.sh milestones` 로 이름 재확인 |
| `invalid priority "xxx"` | high/medium/low 외 값 | `high`, `medium`, `low` 중 하나만 사용 |
| `Title is required` | title 누락 | `--title` 추가 |
| `start_date must be before due_date` | 날짜 순서 오류 | start_date < due_date 확인 |

### 에러 발생 시 복구 흐름

```
400 에러 발생
  ↓
에러 메시지 확인 (어떤 필드가 문제인지)
  ↓
해당 필드의 유효한 값 조회:
  - assignee/reporter/watcher → bash members.sh agents
  - milestone → bash members.sh milestones
  - priority → high / medium / low (고정)
  ↓
정확한 값으로 재시도
```
