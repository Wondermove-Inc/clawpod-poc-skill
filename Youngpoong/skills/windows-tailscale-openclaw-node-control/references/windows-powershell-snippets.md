# Windows PowerShell Snippets

Use these snippets only as user-runnable Windows PC commands. Do not show Agent workspace/Gateway host commands in user-facing docs.

## Install Tailscale

```powershell
winget install --id Tailscale.Tailscale -e
```

## Check Windows identity and Tailscale IP

```powershell
whoami
hostname
$PSVersionTable.PSVersion
$env:USERPROFILE
tailscale ip -4
```

## Check Gateway port from Windows

```powershell
Test-NetConnection -ComputerName <GATEWAY_TAILSCALE_IP> -Port 18789
```

Success:

```text
TcpTestSucceeded : True
```

## OpenSSH Server and Agent public key setup

This changes an optional Windows feature, starts `sshd`, enables automatic startup, may add an inbound TCP/22 firewall rule, and changes SSH key-file ACLs. Provide it only after the user explicitly approves those exact changes for the target PC.

Run in Administrator PowerShell. Replace `<AGENT_PUBLIC_KEY>` with the public key the Agent provides.

```powershell
# OpenSSH Server install/start
Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0
Start-Service sshd
Set-Service -Name sshd -StartupType Automatic

# Firewall rule
if (-not (Get-NetFirewallRule -Name "sshd" -ErrorAction SilentlyContinue) -and
    -not (Get-NetFirewallRule -Name "OpenSSH-Server-In-TCP" -ErrorAction SilentlyContinue)) {
  New-NetFirewallRule `
    -Name "sshd" `
    -DisplayName "OpenSSH Server (sshd)" `
    -Enabled True `
    -Direction Inbound `
    -Protocol TCP `
    -Action Allow `
    -LocalPort 22
}

# User authorized_keys
$sshDir = Join-Path $env:USERPROFILE ".ssh"
New-Item -ItemType Directory -Force -Path $sshDir | Out-Null
$auth = Join-Path $sshDir "authorized_keys"
$pub = '<AGENT_PUBLIC_KEY>'
if (-not (Test-Path $auth)) { New-Item -ItemType File -Path $auth | Out-Null }
if (-not (Select-String -Path $auth -Pattern ([regex]::Escape($pub)) -Quiet)) {
  Add-Content -Path $auth -Value $pub
}
icacls $sshDir /inheritance:r
icacls $sshDir /grant "$env:USERNAME:(OI)(CI)F"
icacls $auth /inheritance:r
icacls $auth /grant "$env:USERNAME:F"

# Administrators authorized_keys, needed for many admin accounts
$adminAuth = "C:\ProgramData\ssh\administrators_authorized_keys"
New-Item -ItemType Directory -Force "C:\ProgramData\ssh" | Out-Null
if (-not (Test-Path $adminAuth)) { New-Item -ItemType File -Path $adminAuth | Out-Null }
if (-not (Select-String -Path $adminAuth -Pattern ([regex]::Escape($pub)) -Quiet)) {
  Add-Content -Path $adminAuth -Value $pub
}
icacls $adminAuth /inheritance:r
icacls $adminAuth /grant "*S-1-5-32-544:F" /grant "SYSTEM:F"

Restart-Service sshd

Write-Host "HOSTNAME:" (hostname)
Write-Host "WHOAMI:" (whoami)
Write-Host "TAILSCALE_IP:" (tailscale ip -4)
Get-Service sshd
```

## Unicode clipboard for Korean text

Use this pattern when direct typing causes mojibake.

```powershell
Add-Type -AssemblyName System.Windows.Forms
[System.Windows.Forms.Clipboard]::SetText('나는 clawpod 서비스 X1테넌트의 민호입니다.', [System.Windows.Forms.TextDataFormat]::UnicodeText)
[System.Windows.Forms.SendKeys]::SendWait('^v')
```
