# Chat — 채널 활성화 스킬 번들

> ClawPoD 에이전트를 각 메신저 채널에 **연결·활성화**하기 위한 스킬 모음
> export 기간: **2026-08-24 ~ 2026-08-26**

6개 메신저 채널(Slack · Telegram · WhatsApp · Google Chat · Discord · LINE)의
활성화 절차를 각각 하나의 스킬로 정리한 번들입니다.

---

## 폴더 구조

```
Chat/
├── README.md              # 이 문서
├── skills/                # 채널 활성화 스킬 6종
│   └── clawpod-<channel>-channel-activation/
│       ├── SKILL.md
│       ├── references/
│       └── scripts/       # 자체 검증 스크립트 (discord · line만)
└── _archive/              # 원본 export zip 6개
```

---

## 스킬 목록

| 채널 | 스킬 | export | 자체 검증 |
|------|------|--------|:---------:|
| Slack | `clawpod-slack-channel-activation` | 08-24 | — |
| Telegram | `clawpod-telegram-channel-activation` | 08-25 | — |
| WhatsApp | `clawpod-whatsapp-channel-activation` | 08-25 | — |
| Google Chat | `clawpod-googlechat-channel-activation` | 08-26 | — |
| Discord | `clawpod-discord-channel-activation` | 08-26 | O |
| LINE | `clawpod-line-channel-activation` | 08-26 | O |

### 문서 구성이 두 세대로 나뉩니다

**1세대 (Slack · Telegram · WhatsApp · Google Chat)** — 레퍼런스 3분할

```
references/onboarding.md              # 채널 앱 생성 ~ 설정 반영
references/<channel>-message-delivery.md   # 메시지 전송 규약
references/troubleshooting.md         # 복구 (Slack은 file-delivery로 대체)
```

**2세대 (Discord · LINE)** — 통합 레퍼런스 + 자체 검증 스크립트

```
references/safe-baseline.md           # Discord: 안전 기준선
references/sources-and-recovery.md    # LINE: 출처·복구 통합
scripts/eval_skill.py                 # 패키지 무결성 자체 검증
```

---

## 공통 설계 원칙

6개 스킬이 공유하는 구조입니다.

**활성화만 담당하고, 실제 전송은 위임합니다.** 모든 스킬의 description이
`WHEN … CAN … BOUNDARY …` 형식으로 경계를 명시합니다. 채널 설정·페어링·헬스체크까지가
이 스킬의 범위이고, 라이브 메시지 발송·업로드·리액션은 각 채널의 메시징 API 표면으로
넘깁니다. 다른 채널 작업도 해당 채널 스킬을 쓰도록 유도합니다.

**자격증명은 SecretRef로만 다룹니다.** 토큰을 채팅에 붙여넣게 하지 않고, 보호된 시크릿
저장소에 직접 캡처합니다. 설정 파일에는 `{ source, provider, id }` 참조만 기록하고
해석된 값은 남기지 않습니다. 로그·진단 출력은 항상 redacted 상태로 다룹니다.

**승인 게이트를 먼저 확인합니다.** config 쓰기, 시크릿 provider 변경, Gateway
reload/restart, webhook·public ingress 변경, 페어링 승인, allowlist·그룹 접근 확대,
라이브 전송, 파괴적 복구 작업은 각각 명시적 승인 없이 진행하지 않습니다.
그룹 접근은 기본 비활성(`groupPolicy: disabled`), DM은 페어링 기반이 기본값입니다.

**실패 시 롤백합니다.** 변경 전 타임스탬프 백업(해석된 시크릿 값 제외)을 만들고,
스키마·시크릿 해석·인증·기동 실패 시 중단 후 백업 복원 → 재검증 → redacted 진단 보고
순서를 따릅니다.

---

## 정리하면서 한 작업

원본 zip 6개는 구조가 제각각이었습니다. 다음을 정규화했습니다.

| 문제 | 조치 |
|------|------|
| 일부 zip은 최상위에 동명 폴더 有(discord·googlechat·slack·telegram), 일부는 flat(line·whatsapp) | `skills/<스킬명>/` 로 통일 |
| `clawpod-slack-*.zip` 에 `__MACOSX/` 리소스 포크 12개 중 6개 포함 | 제외 |
| `.DS_Store` | 제거 |
| googlechat·slack은 zip과 별개로 이미 해제된 폴더가 중복 존재 | zip과 **byte-identical 확인 후** 중복 폴더 제거 |

### 검증 결과

자체 검증 스크립트를 보유한 2종은 정리 후 실제로 실행해 통과를 확인했습니다.

```
clawpod-line-channel-activation     PASS  (8 checks, failures: [])
clawpod-discord-channel-activation  PASS  (6 checks, errors: [])
```

두 스크립트 모두 **파일 목록을 allowlist와 정확히 대조**하므로, 스킬 폴더 안에
파일을 추가하면 검증이 깨집니다. README·메모를 스킬 디렉터리 내부에 넣지 마세요.

```bash
# LINE
python3 Chat/skills/clawpod-line-channel-activation/scripts/eval_skill.py \
  --skill-dir Chat/skills/clawpod-line-channel-activation \
  --json-out /tmp/line.eval.json

# Discord (위치 인자 방식 — 인터페이스가 다릅니다)
python3 Chat/skills/clawpod-discord-channel-activation/scripts/eval_skill.py \
  Chat/skills/clawpod-discord-channel-activation
```

---

## 반입 시 주의사항

- 시크릿 스캔을 수행했고 **실제 자격증명은 검출되지 않았습니다.** 문서에 등장하는
  `secret`·`token` 표현은 모두 "시크릿을 안전하게 다루는 절차"를 설명하는 산문입니다.
- 스킬 설치가 채널 활성화·config 쓰기·라이브 전송을 승인하지 않습니다.
  각 작업은 SKILL.md의 승인 게이트를 따로 통과해야 합니다.
- 1세대 4종에는 자체 검증 스크립트가 없습니다. 반입 후 구조 무결성은 수동 확인이 필요합니다.
- LINE 스킬의 `eval_skill.py` 필수 문자열 목록에는 `/googlechat` 이 포함되어 있습니다
  (Google Chat 스킬에서 파생된 흔적으로 보입니다). 검증은 통과하지만 문자열 목록을
  수정할 때 참고하세요.
