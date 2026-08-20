<#
.SYNOPSIS
Read-only Windows node readiness probe.

.DESCRIPTION
Collects concise JSON evidence for Windows identity, active session, selected processes,
OpenSSH service state, Gateway TCP reachability, and optional MCP TCP reachability.
It does not modify files, services, firewall, registry, tasks, approvals, or secrets.

.PARAMETER GatewayHost
Gateway hostname or IP to test from Windows.

.PARAMETER GatewayPort
Gateway TCP port to test from Windows.

.PARAMETER NodeProcessName
Process name to inspect, default "node".

.PARAMETER McpHost
Optional MCP host to test.

.PARAMETER McpPort
Optional MCP port to test.

.PARAMETER AppProcessName
Optional target application process name to inspect.

.PARAMETER IncludeIdentifiers
Include hostname, username, process owner/PID/start time, and raw quser output. By default these private identifiers are redacted.

.EXAMPLE
powershell -NoProfile -ExecutionPolicy Bypass -File .\verify-windows-node.ps1 -GatewayHost <GATEWAY_HOST> -GatewayPort <PORT> -AppProcessName <APP_PROCESS>
#>

[CmdletBinding()]
param(
  [Parameter(Mandatory=$false)]
  [string]$GatewayHost,

  [Parameter(Mandatory=$false)]
  [int]$GatewayPort,

  [Parameter(Mandatory=$false)]
  [string]$NodeProcessName = "node",

  [Parameter(Mandatory=$false)]
  [string]$McpHost,

  [Parameter(Mandatory=$false)]
  [int]$McpPort,

  [Parameter(Mandatory=$false)]
  [string]$AppProcessName,

  [Parameter(Mandatory=$false)]
  [switch]$IncludeIdentifiers
)

function Test-TcpJson {
  param(
    [string]$HostName,
    [int]$Port
  )
  if ([string]::IsNullOrWhiteSpace($HostName) -or $Port -le 0) {
    return $null
  }
  try {
    $result = Test-NetConnection -ComputerName $HostName -Port $Port -WarningAction SilentlyContinue
    return [ordered]@{
      hostProvided = $true
      port = $Port
      tcpSucceeded = [bool]$result.TcpTestSucceeded
    }
  } catch {
    return [ordered]@{
      hostProvided = $true
      port = $Port
      tcpSucceeded = $false
      error = $_.Exception.Message
    }
  }
}

function Get-OwnerSafe {
  param([int]$ProcessId)
  try {
    $p = Get-CimInstance Win32_Process -Filter ("ProcessId={0}" -f $ProcessId)
    if ($null -eq $p) { return $null }
    $owner = Invoke-CimMethod -InputObject $p -MethodName GetOwner
    if ($owner.ReturnValue -eq 0) {
      return ("{0}\{1}" -f $owner.Domain, $owner.User)
    }
    return $null
  } catch {
    return $null
  }
}

function Get-ProcSummary {
  param([string]$Name)
  if ([string]::IsNullOrWhiteSpace($Name)) { return @() }
  try {
    $items = Get-Process -Name $Name -ErrorAction SilentlyContinue
    return @($items | Select-Object -First 10 | ForEach-Object {
      [ordered]@{
        name = $_.ProcessName
        pid = $(if ($IncludeIdentifiers) { $_.Id } else { $null })
        sessionId = $_.SessionId
        owner = $(if ($IncludeIdentifiers) { Get-OwnerSafe -ProcessId $_.Id } else { $null })
        startTime = $(if ($IncludeIdentifiers) { try { $_.StartTime.ToString("o") } catch { $null } } else { $null })
      }
    })
  } catch {
    return @()
  }
}

function Get-ActiveSessions {
  try {
    $raw = (& quser 2>$null) -join "`n"
    if ([string]::IsNullOrWhiteSpace($raw)) {
      return [ordered]@{ available = $false; raw = $null }
    }
    return [ordered]@{
      available = $true
      raw = $(if ($IncludeIdentifiers) { $raw } else { $null })
      identifiersRedacted = [bool](-not $IncludeIdentifiers)
    }
  } catch {
    return [ordered]@{
      available = $false
      error = $_.Exception.Message
    }
  }
}

function Get-ServiceSummary {
  param([string]$Name)
  try {
    $svc = Get-Service -Name $Name -ErrorAction SilentlyContinue
    if ($null -eq $svc) {
      return [ordered]@{ installed = $false }
    }
    return [ordered]@{
      installed = $true
      status = $svc.Status.ToString()
      startType = $(try { $svc.StartType.ToString() } catch { $null })
    }
  } catch {
    return [ordered]@{
      installed = $false
      error = $_.Exception.Message
    }
  }
}

$result = [ordered]@{
  timestamp = (Get-Date).ToUniversalTime().ToString("o")
  privacy = [ordered]@{
    identifiersIncluded = [bool]$IncludeIdentifiers
    warning = $(if ($IncludeIdentifiers) { "Output contains private host, user, process, and session identifiers. Handle as sensitive diagnostic evidence." } else { $null })
  }
  machine = [ordered]@{
    hostname = $(if ($IncludeIdentifiers) { $env:COMPUTERNAME } else { $null })
    username = $(if ($IncludeIdentifiers) { [System.Security.Principal.WindowsIdentity]::GetCurrent().Name } else { $null })
    userInteractive = [Environment]::UserInteractive
    osVersion = [Environment]::OSVersion.VersionString
  }
  sessions = Get-ActiveSessions
  services = [ordered]@{
    sshd = Get-ServiceSummary -Name "sshd"
  }
  tcp = [ordered]@{
    gateway = Test-TcpJson -HostName $GatewayHost -Port $GatewayPort
    mcp = Test-TcpJson -HostName $McpHost -Port $McpPort
  }
  processes = [ordered]@{
    node = Get-ProcSummary -Name $NodeProcessName
    app = Get-ProcSummary -Name $AppProcessName
  }
}

$result | ConvertTo-Json -Depth 8 -Compress
