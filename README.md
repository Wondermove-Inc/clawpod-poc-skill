# clawpod-poc-organizations

> ClawPoD PoC를 진행하면서 각 고객사 에이전트에 적용한 **Skill / Harness 번들 모음**

이 저장소는 실행 코드베이스가 아니라, PoC 현장에서 검증된 에이전트 자산(Skill·Harness)을
고객사 단위로 보관·이관하기 위한 **아카이브 저장소**입니다.

---

## 저장소 구조

```
clawpod-poc-organizations/
├── README.md              # 이 문서
├── CLAUDE.md              # Claude Code 작업 규칙 (원더무브 플러그인)
│
├── Youngpoong/            # 영풍 PoC — SAP / Windows 자동화 번들
│   ├── README.md          # 번들 원본 README (export 시 동봉)
│   ├── manifest.json      # export 매니페스트 (skill·harness 목록 + 신뢰 상태)
│   ├── skills/            # Skill 5종
│   ├── harnesses/         # Harness 3종
│   └── _archive/          # 원본 export zip 보관
│
├── GSRetail/             # GS리테일 PoC — 팀별 스킬 인벤토리
│   ├── README.md         # 중복 정리 결과 + 팀별 매트릭스
│   ├── skills/           # 고유 스킬 18종 (중복 제거 정본)
│   ├── teams/            # 팀별 인벤토리 4종 (BP·Recruiting·People&Culture·기획보상)
│   └── _archive/         # 원본 export zip 4개
│
└── Chat/                 # 채널 활성화 스킬 (고객사 공통)
    ├── README.md         # 채널별 목록 + 공통 설계 원칙
    ├── skills/           # 채널 활성화 스킬 6종
    └── _archive/         # 원본 export zip 6개
```

고객사별로 최상위 폴더를 하나씩 두고, 그 아래에 `skills/` + `harnesses/` + `manifest.json`
구조를 그대로 유지합니다. `Chat/` 은 특정 고객사에 종속되지 않는 **공통 채널 활성화 스킬**입니다.

---

## 용어

| 구분 | 설명 |
|------|------|
| **Skill** | 에이전트에게 *무엇을 어떤 안전 규칙으로* 수행할지 알려주는 지침 패키지 (`SKILL.md` + `references/`) |
| **Harness** | 에이전트가 실제로 호출하는 **타입 계약 기반 CLI** (`harness.json` + 실행 엔트리포인트). 명령별 승인·부작용 등급이 선언됨 |
| **manifest.json** | export 시점의 skill/harness 목록과 **신뢰(trusted) / 실행가능(run-eligible) 상태** 기록 |

Skill은 판단 기준을 주고, Harness는 그 판단을 **강제**합니다. 두 계층이 짝을 이룰 때만
`security=full, ask=off` 같은 무인 실행 정책이 안전하게 성립합니다.

---

## Youngpoong — 영풍 PoC 번들

export 일자: **2026-08-20** (`Youngpoong/manifest.json` 기준)

### Skills (5)

| Skill | 역할 |
|-------|------|
| [`sap-gui-login-sot`](Youngpoong/skills/sap-gui-login-sot/SKILL.md) | SAP GUI 로그인 SoT. 화면/MCP 객체 상태만을 진실로 취급하고, 자격증명 사용·팝업 복구를 fail-closed로 통제 |
| [`sap-monitoring-workbook-operator`](Youngpoong/skills/sap-monitoring-workbook-operator/SKILL.md) | 정기 SAP CTS 모니터링 워크북 작성. 셀 패리티·캡처 패널 기하·풀해상도 레이아웃 검증을 통과해야만 산출물 인정 |
| [`windows-interactive-gui-sot`](Youngpoong/skills/windows-interactive-gui-sot/SKILL.md) | Windows Session 1(대화형 세션) GUI를 사용자 방해 없이 캡처. 프로세스 상태로 GUI를 추론하는 것을 금지 |
| [`windows-tailscale-openclaw-node-control`](Youngpoong/skills/windows-tailscale-openclaw-node-control/SKILL.md) | 신규 Windows PC를 Tailscale·OpenSSH·OpenClaw Node로 온보딩하고 커맨드/GUI/MCP/영속 실행 게이트를 단계별 검증 |
| [`desktop`](Youngpoong/skills/desktop/SKILL.md) | 네이티브 앱·OS 다이얼로그 조작(v3.0.5). 디스플레이 메트릭 불변 계약, 관찰 우선, 디지스트 바인딩 승인 |

### Harnesses (3)

| Harness | 엔트리포인트 | 주요 명령 | export 시 상태 |
|---------|-------------|----------|---------------|
| [`sap-yp-login`](Youngpoong/harnesses/sap-yp-login/) | `bin/harness.js` (Node) | `doctor` · `status` · `verify-login` · `recover-warning-popup` · `screenshot` · `login` | ✅ trusted / run-eligible |
| [`sap-monitoring-workbooks`](Youngpoong/harnesses/sap-monitoring-workbooks/) | `bin/sap-monitoring-workbooks.js` (Node → Python 백엔드) | `verify` · `inspect-template` · `validate-evidence-image` · `build-workbook` · `validate-workbook` · `render-workbook` | ⚠️ stale / **not run-eligible** |
| [`desktop`](Youngpoong/harnesses/desktop/) | `desktop.py` (Python, v3.0.5) | `environment.preflight` · `ui.observe` · `ui.verify` · `window.*` · `pointer.*` · `keyboard.*` 등 67개 | ✅ trusted / run-eligible |

### 반입 시 주의사항

- **`sap-monitoring-workbooks`는 export 시점에 stale 상태**였습니다. 대상 환경에서 재검증하고
  trusted 처리하기 전까지 실행하지 마세요.
- 번들 설치 자체는 **자격증명 사용·계정 조작·설정 변경·위험 명령 실행을 승인하지 않습니다.**
  각 실행은 별도의 명시적 승인이 필요합니다.
- `sap-yp-login`의 `recover-warning-popup` allowlist는 **의도적으로 비어 있습니다.**
  신뢰 가능한 증거로 정확한 팝업 지문이 증명되기 전까지 채우지 마세요.
- Skill/Harness 문서에는 실제 호스트명·IP·계정·토큰이 들어가지 않습니다. 항상 플레이스홀더를 사용하세요.

### 기대 상태 파라미터 (SAP)

`sap-yp-login` harness 기본값 — 다른 시스템에 적용할 때는 반드시 재설정해야 합니다.

| 항목 | 기본값 |
|------|--------|
| expected system | `YPD` |
| expected client | `700` |
| expected title prefix | `SAP Easy Access` |

---

## GSRetail — GS리테일 PoC 번들

export 일자: **2026-08-21** · 상세는 [GSRetail/README.md](GSRetail/README.md)

4개 팀이 각자 내보낸 패키지를 합치면서 **`SKILL.md` 44벌 → 고유 스킬 18종**으로
중복을 제거했습니다. 정본은 모두 원본과 SHA-256 해시 일치를 확인했습니다.

| 팀 | 제출 내용 | 스킬 수 |
|----|----------|--------|
| BP팀 (Parker/Eva/Blake) | 스킬 + **실행 자산**(scripts·lib·실행파일) + 역할별 권장 | 9 |
| Recruiting팀 | `SKILL.md` 스냅샷 + 역할 매트릭스 | 18 |
| People&Culture팀 (Talia/Eden/Harper) | `SKILL.md` 스냅샷 + 인벤토리 v2 | 18 |
| 기획·보상팀 (Paige 외 4명) | 사용 현황 인벤토리만 (스킬 파일 없음) | — |

**팀별 커스터마이징 2종은 병합하지 않고 `variants/` 로 보존했습니다.**
`tasks`(BP팀 전용 HR 승인 게이트 주의사항)와 `knowledge-ingestion`(팀별 승인 범위 상이)은
한쪽을 버리면 해당 팀의 통제가 사라지므로, 대상 팀에 맞는 버전을 반입해야 합니다.

> `desktop` 스킬이 Youngpoong 번들에도 있지만 **계보가 다릅니다.**
> GSRetail=BP 패키지 기준(2026-06-22), Youngpoong=harness v3.0.5(2026-08-20). 혼용 금지.

---

## Chat — 채널 활성화 스킬 (공통)

export 기간: **2026-08-24 ~ 2026-08-26** · 상세는 [Chat/README.md](Chat/README.md)

ClawPoD 에이전트를 메신저 채널에 연결·활성화하는 스킬 6종입니다. 특정 고객사가 아니라
**모든 PoC에서 공통으로 쓰이는 자산**이라 별도 폴더로 두었습니다.

| 채널 | export | 자체 검증 |
|------|--------|:---------:|
| Slack | 08-24 | — |
| Telegram · WhatsApp | 08-25 | — |
| Google Chat | 08-26 | — |
| Discord · LINE | 08-26 | O (eval 통과 확인) |

6개 스킬 모두 **활성화·설정까지만 담당하고 라이브 메시지 발송은 각 채널 API로 위임**합니다
(description의 `BOUNDARY` 절). 자격증명은 SecretRef 참조로만 다루고, config 쓰기·Gateway
reload·페어링 승인·그룹 접근 확대는 각각 별도 승인 게이트를 거칩니다.

> Discord·LINE 스킬의 `scripts/eval_skill.py` 는 **파일 목록을 allowlist와 정확히 대조**합니다.
> 해당 스킬 디렉터리 안에 README나 메모를 추가하면 검증이 깨집니다.

---

## 사용 방법

번들은 그대로 복사해 대상 ClawPoD 환경의 skill/harness 디렉터리에 배치합니다.

```bash
# 1) 매니페스트로 구성 확인
cat Youngpoong/manifest.json

# 2) harness 계약 확인 (명령·승인 등급·부작용 선언)
cat Youngpoong/harnesses/sap-yp-login/harness.json

# 3) 대상 환경에서 read-only 명령으로 준비 상태 점검
node Youngpoong/harnesses/sap-yp-login/bin/harness.js doctor
```

`desktop` harness는 Linux 전용이며 `openclaw >= 2026.4.11`을 요구합니다
(`Youngpoong/skills/desktop/capability.json` 참조). 버전별 변경·검증 근거는
`Youngpoong/harnesses/desktop/CHANGES-v*.md` 와 `EVIDENCE-v*.md`에 기록되어 있습니다.

---

## 새 고객사 번들 추가하기

1. 최상위에 고객사명 폴더 생성 (예: `GSRetail/`)
2. export zip을 `<고객사>/_archive/` 에 보관
3. zip을 폴더 루트에 해제 → `README.md` · `manifest.json` · `skills/` · `harnesses/` 유지
4. `.pytest_cache`, `__pycache__`, `.DS_Store` 등 빌드 잔여물 제거
5. 이 README의 저장소 구조와 번들 목록 갱신
