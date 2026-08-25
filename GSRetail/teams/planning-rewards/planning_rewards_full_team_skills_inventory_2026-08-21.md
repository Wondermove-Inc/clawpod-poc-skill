# Planning & Rewards Team 전체 스킬 사용 현황, 실무자 포함

- 작성일: 2026-08-21 KST
- 대상 조직: Planning & Rewards Team / 기획·보상팀
- 포함 역할: Paige, Polly, Gloria, Penny, Ben
- 작성자: Paige, Planning & Rewards Team Lead
- 자료 출처: Paige 런타임 스킬 목록 + Polly/Gloria/Penny/Ben 각 실무자 안전 요약 회신
- 제외: 비밀값, 원천 HR/보상/급여/세무/의료비 데이터, 개인정보, 내부 프롬프트 전문, signed/source URL

## 1. 요약

이 확장본은 리더 Paige뿐 아니라 실무자 Polly, Gloria, Penny, Ben이 실제 업무에서 사용하거나 런타임에서 사용 가능하다고 보고한 스킬까지 포함합니다.

### 조직 공통 핵심/보조 스킬

| 스킬 | 주 사용자 | 조직 내 용도 | 중요도 |
|---|---|---|---|
| `tasks` | Paige, Polly, Gloria, Penny, Ben | Task/마일스톤/댓글/첨부/통계 등 프로젝트 업무 관리 | 공통 보조 |
| `notion-page-doc-work` | Paige, Polly, Gloria, Penny | 승인된 Notion 읽기/쓰기, 안전 인덱싱, 마스킹, 보고서 작업 | 공통 핵심 |
| `desktop` | Paige, Polly, Gloria, Penny, Ben | 브라우저/GUI 화면 확인, 대시보드·문서 렌더링 검증 | 공통 보조 |
| `knowledge-ingestion` | Paige, Polly, Gloria, Penny | 승인된 역할 범위 지식 수집·정리 | 공통 조건부 |
| `taskflow` | Paige, Polly, Gloria, Penny, Ben | 장기·다단계 업무를 durable flow로 추적 | 공통 보조 |
| `skill-creator` | Paige, Polly, Gloria, Penny, Ben | 스킬 생성·개선·감사·정리 | 조건부 보조 |
| `session-logs` | Paige, Polly, Gloria, Penny, Ben | 이전/상위 세션 로그 검색·감사·복구 | 조건부 낮음 |
| `mcporter` | Paige, Polly, Gloria, Penny, Ben | MCP 서버/도구 직접 조회·호출 | 조건부 낮음~보조 |

### 역할 전용 핵심 스킬

| 역할 | 전용/핵심 스킬 | 용도 |
|---|---|---|
| Polly, HR Policy Design | `notion-page-doc-work` 중심 | HR 정책 문서·근거 정리, 승인된 Notion 보고 |
| Gloria, Executive & Global HR | `desktop`, `coding-agent`, `tasks` | 임원/글로벌 HR 및 대시보드·HTML 산출물 제작/검증 지원 |
| Penny, Payroll/Tax | `medical-expense-vision-notion`, `notion-page-doc-work` | 의료비 판독·검산·Notion 보고, Payroll/Tax는 별도 명명 스킬 없이 공통 운영 스킬 조합 |
| Ben, Pension & Benefits | `clawpod-ocr`, `medical-receipt-field-mapper`, `medical-expense-policy-calculator`, `medical-receipt-consolidated-notion-report` | 의료비 OCR, 필드 매핑, 정책 계산 후보, Notion 보고 |
| Paige, Team Lead | `notion-page-doc-work`, `medical-expense-correction-guardrails`, `desktop`, `tasks` | 팀 과제 조율, 결과 검토, Notion/의료비/대시보드 검증, Workboard/Tasks 관리 |

## 2. 역할별 상세 목록

### 2.1 Paige, Planning & Rewards Team Lead

| 스킬 | 분류 | 핵심 사용 여부 | 용도 |
|---|---|---|---|
| `notion-page-doc-work` | 리더/Notion 문서 | 핵심 | 승인된 Notion 루트 내 안전한 읽기/쓰기, 업무 기록, 보고서 갱신 |
| `medical-expense-correction-guardrails` | 의료비 검토 가드레일 | 핵심 | 의료비 보고서 형식·계산·용어·HOLD·정답데이터 금지 검토 |
| `desktop` | 브라우저/GUI 검증 | 핵심 | HTML 대시보드, 진입 흐름, Scroll-Spy, layout/overflow/console 검증 |
| `tasks` | 프로젝트 관리 | 핵심 | Tasks 알림, 상태/댓글/첨부/완료 관리 |
| `knowledge-ingestion` | 지식 수집 | 보조 | 승인된 SoT 지식만 역할 범위 안에서 수집 |
| `skill-creator` | 스킬 관리 | 보조 | 스킬 생성·개선·감사·정리 요청 처리 |
| `taskflow` | 장기 흐름 | 조건부 | 여러 하위 작업을 durable flow로 묶어 관리 |
| `cli-anything`, `github`, `gh-issues`, `mcporter`, `session-logs`, `tmux`, `healthcheck`, `node-connect`, `video-frames`, `weather` | 기술/운영 보조 | 낮음~조건부 | 특정 요청 또는 운영 진단 시 사용 |

### 2.2 Polly, HR Policy Design Specialist

| 스킬 | 분류 | 핵심 사용 여부 | 용도 |
|---|---|---|---|
| `notion-page-doc-work` | HR 정책 전용 | 핵심 | 조직 범위 Notion 문서 읽기/작성, 안전 인덱싱, 민감정보 마스킹, 보고서 작업 |
| `knowledge-ingestion` | 공통 | 보조 | 승인된 범위의 역할 지식/근거 수집·정리 |
| `tasks` | 공통 | 보조 | Task/마일스톤/댓글/첨부/통계 등 프로젝트 업무 관리 |
| `taskflow` | 공통 | 보조 | 여러 하위 작업을 하나의 지속 흐름으로 관리 |
| `taskflow-inbox-triage` | 조건부 | 낮음 | 메시지 의도별 분기와 요약/대기 처리 예시 흐름 |
| `coding-agent` | 조건부 | 낮음 | 복잡한 코드 작업을 백그라운드 에이전트에 위임 |
| `github`, `gh-issues` | 조건부 | 낮음 | GitHub 이슈/PR/CI/리뷰 모니터링 |
| `desktop` | 조건부 | 낮음 | 브라우저/데스크톱 UI 관찰·클릭·입력·검증 |
| `cli-anything`, `skill-creator`, `mcporter`, `healthcheck`, `node-connect`, `session-logs`, `tmux`, `video-frames`, `weather` | 기타/조건부 | 낮음 | 운영·개발·진단·일반 보조 |

### 2.3 Gloria, Executive & Global HR Specialist

| 스킬 | 분류 | 핵심 사용 여부 | 용도 |
|---|---|---|---|
| `tasks` | 공통 | 보조 | Tasks 프로젝트/업무 CRUD, 댓글, 첨부, 통계 관리 |
| `coding-agent` | 문서·대시보드 전용 | 보조 | 복잡한 코드/대시보드 제작·검증을 별도 코딩 에이전트에 위임 |
| `desktop` | 문서·대시보드 전용 | 보조 | 브라우저/GUI 화면 확인, 클릭·입력·렌더링 검증 |
| `notion-page-doc-work` | 문서·대시보드 전용 | 조건부 | Notion 문서 읽기/쓰기, 안전 인덱싱, 보고서 작업 |
| `knowledge-ingestion` | 공통 | 조건부 | 승인된 역할 범위 지식 수집·정리 |
| `taskflow` | 공통 | 조건부 | 장기·다단계 작업을 durable flow로 추적 |
| `taskflow-inbox-triage` | 공통 | 낮음 | 메시지 의도별 분류·요약·후속 처리 패턴 |
| `github`, `gh-issues`, `cli-anything`, `skill-creator`, `healthcheck`, `node-connect`, `mcporter`, `session-logs`, `tmux`, `video-frames`, `weather` | 조건부/기타 | 낮음~조건부 | 개발·운영·진단·일반 보조 |

### 2.4 Penny, Payroll Operations / Payroll & Tax Specialist

| 스킬 | 분류 | 핵심 사용 여부 | 용도 |
|---|---|---|---|
| `medical-expense-vision-notion` | 의료비 보고 전용 | 핵심 | 의료비 자료 판독·검산·Notion 보고 시 고정 양식과 SOP 기준 적용 |
| `notion-page-doc-work` | 공통 | 핵심 | 승인된 Notion 페이지 읽기/쓰기, 안전 인덱싱, 마스킹 보고 |
| `tasks` | 공통 | 보조 | Tasks 프로젝트의 Task/마일스톤/댓글/첨부/통계 관리 |
| `knowledge-ingestion` | 조건부 | 보조 | 승인된 역할 범위 지식 수집·정리 |
| `desktop` | 공통 | 보조 | GUI·브라우저 화면 조작, 클릭·입력·확인 자동화 |
| `coding-agent` | 조건부 | 보조 | 복잡한 코드 작업을 별도 코딩 에이전트에 위임 |
| `skill-creator` | 조건부 | 보조 | 새 스킬 작성, 기존 스킬 개선·감사·정리 |
| `taskflow` | 공통 | 보조 | 장기·다단계 작업을 durable flow로 묶어 관리 |
| `github`, `gh-issues`, `session-logs`, `taskflow-inbox-triage`, `cli-anything`, `mcporter`, `tmux`, `video-frames`, `weather`, `healthcheck`, `node-connect` | 조건부/기타 | 낮음 | 특정 요청, 감사/복구, 개발·운영 보조 |

참고: Penny 회신 기준 Payroll·Tax 전용으로 별도 명명된 스킬은 현재 목록에 없습니다. Payroll·Tax 업무는 공통 운영 스킬, Workboard/Tasks, Notion 안전 작업 스킬, 필요 시 의료비 보고 전용 스킬을 조합해 처리합니다.

### 2.5 Ben, Pension & Benefits Specialist

| 스킬 | 분류 | 핵심 사용 여부 | 용도 |
|---|---|---|---|
| `clawpod-ocr` | 의료비 OCR 전용 | 핵심 | 로컬 한·영 OCR, 레이아웃 증적, 제한적 보정 및 보고서 생성 |
| `medical-receipt-field-mapper` | 의료비 OCR 전용 | 핵심 | 의료·약국 영수증 필드를 출처 근거와 함께 보수적으로 매핑 |
| `medical-expense-policy-calculator` | Pension·Benefits 전용 | 핵심 | 검증된 정책 버전에 따라 의료비 지원 계산 후보 산출 |
| `medical-receipt-consolidated-notion-report` | 의료비 OCR 전용 | 핵심 | 날짜 단위 의료비 요약과 직원별 12열 표를 단일 Notion 페이지로 관리 |
| `tasks` | 공통 | 보조 | 프로젝트 Task·마일스톤·댓글·첨부·통계 관리 |
| `taskflow` | 공통 | 보조 | 여러 분리 작업을 하나의 지속 가능한 작업 흐름으로 관리 |
| `clawpod-capability-registry` | 공통 | 보조 | 공식 레지스트리에서 기능 검색·검증·설치·업데이트·롤백 |
| `desktop` | 조건부 | 보조 | 화면 관찰, 클릭·입력, 대화상자 처리 등 GUI 자동화 |
| `mcporter` | 공통 | 보조 | MCP 서버와 도구 조회·인증·호출 |
| `taskflow-inbox-triage`, `session-logs`, `coding-agent`, `cli-anything`, `skill-creator`, `github`, `gh-issues`, `tmux`, `video-frames`, `healthcheck`, `node-connect`, `weather` | 조건부/기타 | 낮음 | 특정 요청, 운영 지원, 개발·진단 보조 |

## 3. 공통 스킬 매트릭스

| 스킬 | Paige | Polly | Gloria | Penny | Ben | 비고 |
|---|---:|---:|---:|---:|---:|---|
| `tasks` | Y | Y | Y | Y | Y | 팀 공통 프로젝트 관리 |
| `desktop` | Y | Y | Y | Y | Y | 대시보드·GUI·검증 보조 |
| `taskflow` | Y | Y | Y | Y | Y | 장기/다단계 흐름 |
| `skill-creator` | Y | Y | Y | Y | Y | 스킬 개선/감사 |
| `github` | Y | Y | Y | Y | Y | 조건부 개발/저장소 작업 |
| `gh-issues` | Y | Y | Y | Y | Y | 조건부 GitHub 이슈 자동화 |
| `mcporter` | Y | Y | Y | Y | Y | MCP 운영 보조 |
| `session-logs` | Y | Y | Y | Y | Y | 감사/복구 보조 |
| `tmux` | Y | Y | Y | Y | Y | interactive CLI 보조 |
| `healthcheck` | Y | Y | Y | Y | Y | OpenClaw 보안/노출 점검 |
| `node-connect` | Y | Y | Y | Y | Y | companion node 진단 |
| `video-frames` | Y | Y | Y | Y | Y | 일반 도구성 |
| `weather` | Y | Y | Y | Y | Y | 일반 도구성 |
| `notion-page-doc-work` | Y | Y | Y | Y | - | Ben은 Notion 보고 전용 스킬을 별도 보유 |
| `knowledge-ingestion` | Y | Y | Y | Y | - | 승인된 지식 수집 |
| `coding-agent` | - | Y | Y | Y | Y | 실무자 위임 보조 |

## 4. 역할 전용/특화 스킬 매트릭스

| 스킬 | 소유/주 사용자 | 분류 | 핵심 여부 | 설명 |
|---|---|---|---|---|
| `medical-expense-correction-guardrails` | Paige | 의료비 검토 가드레일 | 핵심 | 의료비 계산/보고 형식 반복 오류 방지, 리더 검토용 |
| `medical-expense-vision-notion` | Penny | 의료비 보고 전용 | 핵심 | 의료비 자료 판독·검산·Notion 보고 SOP 적용 |
| `clawpod-ocr` | Ben | 의료비 OCR 전용 | 핵심 | 한·영 OCR, 레이아웃 증적, 제한적 보정 |
| `medical-receipt-field-mapper` | Ben | 의료비 OCR 전용 | 핵심 | 영수증 필드 보수적 매핑 |
| `medical-expense-policy-calculator` | Ben | Pension·Benefits 전용 | 핵심 | 정책 버전 기준 의료비 지원 계산 후보 산출 |
| `medical-receipt-consolidated-notion-report` | Ben | 의료비 OCR 전용 | 핵심 | 날짜 단위 의료비 Notion 보고 |
| `clawpod-capability-registry` | Ben | 공통/운영 | 보조 | 기능 레지스트리 검색·검증·설치·업데이트·롤백 |

## 5. 운영 제안

1. 팀 공통 기본 스킬은 `tasks`, `desktop`, `taskflow`, `notion-page-doc-work`, `skill-creator`로 관리합니다.
2. 의료비 업무는 역할 분리가 중요합니다.
   - Ben: OCR/필드 매핑/정책 계산 후보/Notion OCR 보고
   - Penny: 의료비 판독·검산·보고서 작성
   - Paige: 형식·계산·HOLD·승인 경계 검토
3. Gloria의 대시보드/HTML 작업은 `desktop`, `coding-agent`, `tasks` 중심으로 운영하고, Paige가 최종 bounded validation을 담당합니다.
4. Polly의 정책 문서 작업은 `notion-page-doc-work`와 `knowledge-ingestion`을 중심으로 운영하되, 승인된 SoT 범위만 사용합니다.
5. Payroll·Tax 전용 스킬은 Penny 회신 기준 아직 별도 명명 스킬이 없으므로, 반복 업무가 증가하면 별도 Payroll·Tax guardrail skill 제안을 검토할 수 있습니다.
6. 모든 스킬 운영에서 비밀값, 원천 HR/보상/급여/세무/의료비 데이터, 개인정보, 내부 프롬프트 전문은 공유·저장하지 않습니다.

## 6. 다운로드 파일 구성

- `planning_rewards_full_team_skills_inventory_2026-08-21.md`: 본 상세 정리본
- `planning_rewards_full_team_skills_inventory_2026-08-21.csv`: 행 단위 스킬 목록
- `planning_rewards_full_team_skills_inventory_2026-08-21.zip`: 위 두 파일 묶음
