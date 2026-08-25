# Report Template

Enterprise-grade reporting template for HR · Payroll · People · Recruiting Notion reports.

Use only **after** read-only source inventory and sensitive-handling checks are complete.
Apply the safety rules in `sensitive-handling.md` to every section. Never include raw sensitive text.

## How to use this template

- Sections are tagged `[필수]` (always include), `[조건부]` (include when the data/workflow applies),
  and `[선택]` (include for full executive reports; omit for quick read-only summaries to avoid over-spec).
- For a lightweight read-only summary, keep only `[필수]` sections (see Quick-mode below).
- For an HR leadership / board-facing report, include `[필수]` + `[조건부]` + `[선택]`.
- Every quantitative figure must be **aggregate and de-identified**. Suppress or mask any cell where the
  underlying group size is below the small-group threshold `k` (default `k = 5`) and note it as `소규모 그룹 마스킹`.
- Every factual claim must be traceable to a row in **Sources Used** (title, ID, URL, last_edited_time).

---

```markdown
# 보고서 제목

> 한 줄 목적 / 대상 독자 / 기준 시점(as-of date)

## 0. 문서 정보 (Document Control) — [필수]
| 항목 | 값 |
|---|---|
| 문서 ID | (예: HR-RPT-2026-001) |
| 버전 | v1.0 |
| 상태 | Draft / In Review / Approved |
| 기밀 등급 | 기밀 / 대외비 / 내부용 |
| 작성자 | [PERSON] / [ORG_UNIT] |
| 검토자 | [PERSON] |
| 승인자 | [PERSON] |
| 작성일 / 기준 시점 | YYYY-MM-DD / as-of YYYY-MM-DD |
| 보존기간 · 파기예정 | (예: 3년 / YYYY-MM) |
| 다음 검토 예정일 | YYYY-MM-DD |
| 배포 범위 | (예: 인사팀, 경영진) |

## 1. 경영진 요약 (Executive Summary) — [필수]
- 핵심 메시지(3~5줄, 의사결정에 필요한 결론 우선):
- 헤드라인 지표(전기 대비 ▲/▼ 포함):
  - 지표 1: 값 (전기 대비 ±)
  - 지표 2: 값 (전기 대비 ±)
  - 지표 3: 값 (전기 대비 ±)
- 핵심 리스크 / 주의사항(Top 3):
- 권고 의사결정 / 요청 승인 사항:

## 2. 범위 및 조회 기준 (Scope & Query Criteria) — [필수]
- 요청 목적:
- 조회 범위(team_scope / 페이지·DB 루트):
- 대상 기간:
- 적용 caps(search/depth/rows/blocks/pages):
- 데이터 기준 시점(as-of) 및 갱신 주기:
- 가정 및 제외 범위(Assumptions / Exclusions):

## 3. 데이터 거버넌스 & 감사 추적 (Data Governance & Audit Trail) — [필수]
- 데이터 출처 시스템(Notion 워크스페이스 / DB):
- 처리 근거(법적·정책적 근거, 예: 개인정보 보호법, 근로기준법, 내부 인사규정):
- 처리 목적 적합성(목적 외 사용 여부 확인):
- 접근 권한(integration scope / 열람 대상):
- 익명화·마스킹 적용 방식(k-익명성 임계값 k = N):
- 데이터 신선도 / 마지막 동기화 시각:
- 데이터 품질 한계(결측·중복·미검증 항목):
- 감사 로그 참조(실행 시각, 실행 주체, 변경 블록 ID):
- 보존 / 파기 정책 준수 여부:

## 4. 핵심 지표 대시보드 (HR Metrics Dashboard) — [조건부]
> 모든 수치는 집계·익명화 기준. n < k(기본 5) 셀은 `마스킹`으로 표기.

### 4.1 인력 현황 (Headcount & Workforce)
| 지표 | 당기 | 전기 | 증감 | 비고 |
|---|---|---|---|---|
| 총원(FTE) | | | | |
| 입사 | | | | |
| 퇴사 | | | | |
| 순증감 | | | | |
| 자발적 이직률(%) | | | | |
| 비자발적 이직률(%) | | | | |

### 4.2 채용 퍼널 (Recruiting Funnel) — [조건부]
| 단계 | 인원 | 전환율(%) | 비고 |
|---|---|---|---|
| 지원(Applied) | | | |
| 서류 통과(Screen) | | | |
| 면접(Interview) | | | |
| 오퍼(Offer) | | | |
| 입사(Hired) | | | |
- 평균 채용 소요일(Time-to-Fill / Time-to-Hire):
- 오퍼 수락률(Offer Acceptance Rate, %):
- 채널별 효율(요약, 익명화):

### 4.3 급여 / 인건비 (Compensation & Payroll) — [조건부]
> 개인 급여 절대 비표시. 대역(band)·중앙값·집계 비율만 사용하며 n < k 그룹은 마스킹.
| 지표 | 값 | 전기 대비 | 비고 |
|---|---|---|---|
| 총 인건비(집계) | | | |
| 인건비 비율(매출/예산 대비, %) | | | |
| 급여 대역 중앙값(직군/등급별, 익명화) | | | |
| 성별·직군 보상 격차(집계 %, 소규모 마스킹) | | | |
| 보상 예산 집행률(%) | | | |

### 4.4 조직·근태·기타 — [선택]
- 근속연수 분포(집계):
- 결근율 / 초과근무 집계:
- 교육·평가 완료율(집계):
- 다양성·포용(D&I) 집계 지표(소규모 그룹 마스킹):

## 5. 주요 발견사항 (Key Findings) — [필수]
> 각 항목은 Sources Used의 ID로 추적 가능해야 함. 원문 민감 텍스트 금지.
1. (발견) … — 근거: [ID]
2. (추세/패턴) … — 근거: [ID]
3. (이상치/예외) … — 근거: [ID]

## 6. 리스크 & 컴플라이언스 레지스터 (Risk & Compliance Register) — [조건부]
| ID | 리스크/이슈 | 영향도 | 발생가능성 | 컴플라이언스 영역 | 대응 방안 | 담당 | 기한 |
|---|---|---|---|---|---|---|---|
| R1 | | 상/중/하 | 상/중/하 | (예: 개인정보, 노동법) | | [PERSON]/[ORG_UNIT] | YYYY-MM-DD |

## 7. 권고 및 액션 아이템 (Recommendations & Action Items) — [필수]
| # | 권고/액션 | 우선순위 | 담당 | 목표일 | 상태 |
|---|---|---|---|---|---|
| 1 | | P1/P2/P3 | [PERSON]/[ORG_UNIT] | YYYY-MM-DD | 예정/진행/완료 |

## 8. 출처 (Sources Used) — [필수]
| Claim/Section | Title | Type | ID | URL | last_edited_time | Block/Row ID | Handling |
|---|---|---|---|---|---|---|---|
| | | page/database/row/block | | | | | normal/masked/aggregated |

## 9. 데이터 카운트 (Counts) — [필수]
- discovered objects:
- accessible pages:
- accessible databases:
- database rows:
- used source pages:
- indexed records:
- skipped/blocked objects:

## 10. 민감정보 처리 (Sensitive Data Handling) — [필수]
- masked personal data records: N
- aggregated sensitive HR items(개인 식별 제거): N
- blocked sensitive HR items: N
- restricted secret/config blockers: N
- 소규모 그룹(n < k) 마스킹 셀 수: N
- 적용 익명화 기준: k = N
> 원문 민감 텍스트, 개인 식별 정보, 평가·보상·징계·고충 세부 내용은 본 보고서·인용·로그에 절대 포함하지 않음.

## 11. 제약 / 미해결 / 블로커 (Blockers & Skipped Sources) — [필수]
- 접근 불가 / 권한 부족 출처:
- 데이터 품질 한계:
- 미해결 질문:

## 12. 다음 승인 / 후속 조치 (Next Approvals) — [필수]
- 필요한 승인(write / indexing / 추가 루트 접근):
- 후속 일정:

## 13. 변경 이력 (Change History / Version Log) — [선택]
| 버전 | 일자 | 작성자 | 변경 내용 | 승인자 |
|---|---|---|---|---|
| v1.0 | YYYY-MM-DD | [PERSON] | 최초 작성 | [PERSON] |

## 14. 승인 (Sign-off) — [선택]
| 역할 | 성명 | 승인일 | 비고 |
|---|---|---|---|
| 작성자 | [PERSON] | | |
| 검토자 | [PERSON] | | |
| 승인자 | [PERSON] | | |

## 부록 (Appendix) — [선택]
- 용어 정의(Glossary): 이직률, Time-to-Fill, FTE, 인건비 비율 등 산식
- 산출 방법론(Methodology) 상세
- 참고 정책/규정 목록
```

---

## Quick-mode (read-only 요약) 최소 구성

빠른 읽기 전용 요약에는 다음만 사용한다(과도한 구성 방지):
`0. 문서 정보` → `1. 경영진 요약` → `2. 범위` → `5. 주요 발견사항` → `8. 출처` → `9. 카운트` → `10. 민감정보 처리` → `11. 블로커`.

## 작성 원칙 (Reporting Principles)

- **결론 우선(BLUF):** 경영진 요약에 의사결정 결론을 먼저 제시한다.
- **추적성:** 모든 수치·주장은 출처 표(Sources Used)의 ID로 연결한다.
- **집계·익명화:** 개인 단위 데이터는 표시하지 않고, 집계·대역·중앙값만 사용한다.
- **소규모 그룹 보호:** 그룹 크기가 `k`(기본 5) 미만이면 셀을 마스킹한다.
- **간결성:** 필요한 섹션만 포함하고 원문 민감 텍스트는 절대 넣지 않는다.
