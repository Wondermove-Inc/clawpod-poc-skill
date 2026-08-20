# User-Facing Windows PC Connection Manual Template

Use this reference when writing instructions for end users. Show only Windows PC commands and ClawPod chat prompts. Hide Agent workspace/Gateway host/internal commands.

## Whole-request chat prompt

```text
내 Windows PC를 ClawPod Agent가 제어할 수 있는 Node로 붙이고 싶어.

내가 할 일은 최소화해줘.
Agent workspace에서 실행하는 내부 명령어는 보여줄 필요 없어.
내가 Windows PC에서 입력해야 하는 명령과 ClawPod 채팅창에 입력해야 하는 말만 알려줘.

진행 방식은 다음으로 해줘.
1. Tailscale로 내 Windows PC와 Agent host를 같은 tailnet에 연결
2. Agent SSH public key 생성 후 내가 Windows PC에 등록
3. Windows PC OpenSSH 접속 확인
4. Windows PC에 OpenClaw CLI/package 설치 후 Node host 모드 실행
5. Gateway에 Node pairing 승인
6. Node 상태와 앱 실행 권한 테스트

secret, token, private key, password는 채팅에 출력하지 마.
```

## Architecture summary

```text
ClawPod Agent / OpenClaw Gateway
  ↕ Tailscale private VPN
Windows PC
  - Tailscale
  - OpenSSH Server
  - OpenClaw Node
  - optional GUI apps, Edge/Word/Notepad
```

## Step-by-step user flow

| Step | User does | Agent does | Success criteria |
|---|---|---|---|
| 1 | Install/login Tailscale on Windows | Prepare Agent host Tailscale login | Windows has Tailscale IP |
| 2 | Approve Agent Tailscale login URL | Join same tailnet | Agent can see/reach Windows PC |
| 3 | Run Windows identity check | Map SSH username and PC identity | Tailscale IP, hostname, whoami known |
| 4 | Ask Agent for SSH public key | Generate key and provide public key only | Public key ready, private key hidden |
| 5 | Run Admin PowerShell OpenSSH/key script | Verify SSH login | Key-based SSH succeeds |
| 6 | Ask Agent to install/connect Node | Install Node.js/OpenClaw, safe token injection, run node | Pairing request appears |
| 7 | Confirm PC name/IP for pairing | Approve required device pairing and node pairing | paired · connected with commands available |
| 8 | Ask for app/capability tests | Verify system/browser/app launch | Notepad/Edge test succeeds |

## Common ClawPod chat prompts

### Agent Tailscale login

```text
내 Windows PC와 같은 Tailscale 계정으로 Agent host도 Tailscale에 로그인해줘. 로그인 URL이 나오면 나에게 알려줘.
```

### SSH public key

```text
내 Windows PC에 SSH 접속할 수 있도록 Agent용 SSH key를 만들어줘.
내가 Windows PC PowerShell에 붙여넣을 public key만 알려줘.
private key나 token은 절대 채팅에 출력하지 마.
```

### SSH verification

```text
Windows PC SSH 설정을 끝냈어.
아래 정보로 SSH 접속 확인해줘.

- Windows PC Tailscale IP: <TAILSCALE_IP>
- Windows SSH 사용자명: <Microsoft 계정 이메일 또는 로컬 사용자명>
- whoami 결과: <WHOAMI>
- Hostname: <HOSTNAME>

비밀번호는 채팅에 쓰지 않을게. 등록한 SSH public key로 접속해줘.
접속 확인 후 결과를 알려줘.
```

### Node install/connect

```text
SSH 접속이 확인됐으니, 내 Windows PC에 OpenClaw CLI/package를 설치하고 Node host 모드로 실행해서 ClawPod Agent Gateway에 연결해줘.

사람이 직접 입력해야 하는 명령이 있으면 Windows PC용 명령만 알려줘.
Agent workspace에서 실행하는 내부 명령은 보여주지 않아도 돼.
토큰이나 비밀번호는 채팅에 출력하지 마.
```

### Pairing

```text
Windows PC의 device pairing과 node pairing 요청이 생겼는지 확인해줘.
내 PC 이름과 Tailscale IP가 맞으면 필요한 두 pairing을 승인하고,
Node가 connected 상태인지와 명령 capability가 활성화됐는지 알려줘.
```

### App and GUI tests

```text
Windows PC Node 연결 상태와 capability를 확인해줘.
그리고 Notepad 실행, Edge 실행, <TARGET_APP_OR_SITE> 접속까지 안전한 테스트를 해줘.
내 화면 확인이 필요하면 알려줘.
```

```text
GUI 테스트 전에 Edge 창을 하나만 남기고, 테스트 대상 사이트만 열어서 진행해줘.
클릭 전후 화면을 캡처해서 확인하고, 대상 메뉴가 보이지 않으면 클릭하지 말고 원인을 보고해줘.
```
