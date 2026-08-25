# GS리테일 PoC — 팀별 스킬 인벤토리 번들

> ClawPoD PoC 진행 중 GS리테일 4개 팀에서 수집한 **에이전트 스킬 인벤토리**
> export 일자: **2026-08-21**

4개 팀이 각각 내보낸 패키지에는 동일한 스킬이 여러 번 중복 포함되어 있었습니다.
이 폴더는 **스킬 정본을 한 벌로 합치고(dedupe)**, **팀별 인벤토리 문서는 팀 단위로 분리**해
정리한 결과입니다.

---

## 폴더 구조

```
GSRetail/
├── README.md              # 이 문서
├── skills/                # 고유 스킬 18종 (중복 제거된 정본)
│   └── <skill>/
│       ├── SKILL.md
│       ├── (scripts/ · lib/ · references/ — BP 패키지가 제공한 실행 자산)
│       └── variants/      # 팀별 커스터마이징 차이가 있는 경우만
├── teams/                 # 팀별 인벤토리·역할 매트릭스 (4개 팀)
│   ├── bp/
│   ├── recruiting/
│   ├── people-culture/
│   └── planning-rewards/
└── _archive/              # 원본 export zip 4개
```

---

## 중복 정리 결과

원본 4개 zip에는 `SKILL.md` 가 **44벌** 들어 있었고, 실제 고유 스킬은 **18종**이었습니다.

| 구분 | 수량 |
|------|------|
| 원본 `SKILL.md` 총 개수 | 44 |
| 고유 스킬 (정본) | **18** |
| 완전 동일(byte-identical) 중복 제거 | 16종 |
| 팀별 내용 차이로 variants 보존 | 2종 |

정본 18개는 모두 **원본과 SHA-256 해시 일치**를 확인했습니다.

### 팀별 스킬 보유 매트릭스

| 스킬 | BP | Recruiting | People&Culture | 실행 자산 |
|------|:--:|:----------:|:--------------:|-----------|
| `cli-anything` | O | O | O | HARNESS.md |
| `coding-agent` | O | O | O | — |
| `desktop` | O | O | O | `desktop` 실행파일 · `lib/` · `scripts/` |
| `github` | O | O | O | — |
| `knowledge-ingestion` | O | O | O | 주의: variants 3종 |
| `notion-page-doc-work` | O | O | O | `references/` |
| `session-logs` | O | O | O | — |
| `skill-creator` | O | O | O | `scripts/` · license.txt |
| `tasks` | O | O | O | `scripts/` (7종) · 주의: variants 2종 |
| `gh-issues` | — | O | O | — |
| `healthcheck` | — | O | O | — |
| `mcporter` | — | O | O | — |
| `node-connect` | — | O | O | — |
| `taskflow` | — | O | O | — |
| `taskflow-inbox-triage` | — | O | O | — |
| `tmux` | — | O | O | — |
| `video-frames` | — | O | O | — |
| `weather` | — | O | O | — |

BP 패키지만 실행 자산(`scripts/`, `lib/`, 실행파일)을 포함했고, Recruiting·People&Culture
패키지는 `SKILL.md` 스냅샷만 포함했습니다. 따라서 정본은 **BP 자산 + 공통 SKILL.md** 조합입니다.

### variants — 팀별 커스터마이징 (병합하지 않고 보존)

두 스킬은 팀마다 내용이 달라 **자동 병합하지 않았습니다.** 팀 고유의 안전 규칙이
들어 있어 한쪽을 버리면 해당 팀 통제가 사라지기 때문입니다.

**`skills/tasks/`** — BP팀 확장본

- 정본(`SKILL.md`): Recruiting·People&Culture 공통본 (2개 팀 동일)
- `variants/bp.SKILL.md`: 위 공통본 + **「BP팀 사용 주의」 섹션 7줄** 추가
  (예시 assignee/milestone을 실제 조직 권한으로 간주 금지, HR 민감 원문 저장 금지,
  employment-impact·보상·징계 작업 시 Parker/CHO 승인 게이트 확인)

**`skills/knowledge-ingestion/`** — 3개 팀 모두 상이 (12행 1줄만 차이)

- 정본(`SKILL.md`): BP 버전 — 담당자명 없는 중립 표현
- `variants/recruiting.SKILL.md`: 담당자(Harin) 지정 표현
- `variants/people-culture.SKILL.md`: **live/shared 배포에 별도 승인** 요구 추가

> BP팀 또는 People&Culture팀 환경에 반입할 때는 정본이 아니라 해당 팀 variant를
> 사용해야 팀 통제가 유지됩니다.

---

## 팀별 인벤토리 (`teams/`)

| 팀 | 폴더 | 포함 문서 | 대상 인원 |
|----|------|----------|----------|
| **BP팀** | `teams/bp/` | README.md · manifest.json · manifest.csv | Parker(리드), Eva, Blake |
| **Recruiting팀** | `teams/recruiting/` | 인벤토리 md·csv·json · 역할 매트릭스 csv | 실무자 포함 확장본 |
| **People&Culture팀** | `teams/people-culture/` | 인벤토리 v2 md·csv·json | Talia(리드), Eden, Harper |
| **기획·보상팀** | `teams/planning-rewards/` | 전체 사용 현황 md·csv | Paige(리드), Polly, Gloria, Penny, Ben |

기획·보상팀 패키지는 **인벤토리 문서만** 포함하고 `SKILL.md` 파일은 없습니다
(사용 현황 조사 결과만 제출).

각 팀 README에 **역할별 권장 스킬**이 정리되어 있습니다. 예: BP팀은 리드(Parker)에게
`notion-page-doc-work` · `tasks` · `knowledge-ingestion` · `session-logs` · `skill-creator`,
실무자(Eva/Blake)에게 `desktop` 을 추가 권장합니다.

---

## 반입 시 주의사항

- **HR 민감정보**: 원본 패키지 작성 시 비밀값·토큰·인증정보·개인 HR 원문·평가 원문·
  보상/징계/고충/후보자 세부 원문은 **제외**되었습니다. 정리 과정에서 시크릿·PII 스캔을
  재수행했고 검출된 항목은 없습니다 (문서 내 `$GH_TOKEN` 등 플레이스홀더만 존재).
- **스킬 파일은 절차 문서일 뿐**이며, 실제 권한·승인은 별도 운영정책과 도구 승인을 따릅니다.
  설치 자체가 Notion 쓰기·권한 변경·자격증명 사용을 승인하지 않습니다.
- **variants가 있는 2개 스킬**은 위 표를 확인하고 대상 팀에 맞는 버전을 반입하세요.
- `desktop` 스킬의 실행 자산은 BP 패키지 기준(2026-06-22)이며, Youngpoong 번들의
  `desktop` harness(v3.0.5, 2026-08-20)와는 **다른 계보**입니다. 혼용하지 마세요.

---

## 재현 방법

원본 zip은 `_archive/` 에 그대로 보존되어 있습니다.

```bash
unzip -l GSRetail/_archive/BP_team_skills_download_2026-08-21.zip
```

정본 무결성 확인:

```bash
shasum -a 256 GSRetail/skills/*/SKILL.md
```
