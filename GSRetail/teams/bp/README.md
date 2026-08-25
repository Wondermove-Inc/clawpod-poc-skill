# BP팀 사용 스킬 다운로드 패키지

생성일: 2026-08-21 18:14 KST

## 포함 범위
이 패키지는 Parker/BP팀 조직에서 현재 업무에 사용하는 스킬과, Eva/Blake 같은 실무자가 함께 사용할 가능성이 높은 실무 스킬을 포함합니다.

## 포함 스킬
- `notion-page-doc-work`: Notion 문서/페이지 작업, 안전 조회, 마스킹, 승인 기반 쓰기 (BP 공통, Eva/Blake 실무)
- `tasks`: Tasks 프로젝트/마일스톤/댓글/첨부/통계 관리 (BP 공통, 실무자 업무관리)
- `knowledge-ingestion`: 승인된 SoT 지식 수집, 민감 원문 제외 (BP 공통, 지식관리)
- `desktop`: 브라우저/GUI 조작과 렌더링 검증 (실무자 화면검증/자동화)
- `cli-anything`: GUI/저장소용 CLI harness 생성·검증 (반복도구 자동화)
- `coding-agent`: 큰 개발/리팩터링/검토 작업 위임 (개발/프로토타입 제작)
- `github`: GitHub 이슈/PR/CI/API 작업 (개발/협업)
- `session-logs`: 세션 로그 검색·분석 (운영/감사)
- `skill-creator`: 스킬 생성·개선·감사 (역량관리)

## 역할별 권장 사용

### Parker, BP Team Lead
- `notion-page-doc-work`
- `tasks`
- `knowledge-ingestion`
- `session-logs`
- `skill-creator`

### Eva, Performance Evaluation Specialist
- `notion-page-doc-work`
- `tasks`
- `knowledge-ingestion`
- `desktop`

### Blake, Business HR Partner
- `notion-page-doc-work`
- `tasks`
- `knowledge-ingestion`
- `desktop`

### 개발/프로토타입 지원 시
- `coding-agent`
- `github`
- `cli-anything`

## 보안/HR 민감정보 주의
- 비밀, 토큰, 인증정보, 개인 HR 원문, 평가 원문, 보상/징계/고충/후보자 세부 원문은 포함하지 않았습니다.
- Notion 쓰기/업로드/공유/권한 변경은 정확한 대상, 범위, 승인 경계, 현재 턴 승인 없이는 수행하지 않습니다.
- 스킬 파일은 절차와 사용법이며, 실제 권한/승인은 별도 운영정책과 도구 승인에 따릅니다.
