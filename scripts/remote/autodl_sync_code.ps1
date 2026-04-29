param(
    [string]$Server = "connect.westc.seetacloud.com",
    [int]$Port = 17862,
    [string]$User = "root",
    [string]$LocalRoot = "D:\Z\graduation_yolo",
    [string]$RemoteRoot = "/root/autodl-tmp/graduation_yolo",
    [switch]$StartSystem,
    [string]$Device = "cuda:0",
    [int]$Imgsz = 896
)

$ErrorActionPreference = "Stop"

function Invoke-NativeCommand {
    param(
        [Parameter(Mandatory = $true)]
        [string]$FilePath,
        [Parameter(Mandatory = $true)]
        [object[]]$Arguments
    )

    & $FilePath @Arguments
    if ($LASTEXITCODE -ne 0) {
        $argText = ($Arguments -join " ")
        throw "command failed ($LASTEXITCODE): $FilePath $argText"
    }
}

function Resolve-ToolPath {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ToolName
    )

    $candidates = @(
        (Get-Command $ToolName -ErrorAction SilentlyContinue).Source,
        (Join-Path $env:WINDIR "System32\OpenSSH\$ToolName"),
        (Join-Path $env:WINDIR "Sysnative\OpenSSH\$ToolName")
    ) | Where-Object { $_ } | Select-Object -Unique

    foreach ($candidate in $candidates) {
        if (Test-Path $candidate) {
            return $candidate
        }
    }

    throw "tool not found: $ToolName"
}

$SshExe = Resolve-ToolPath -ToolName "ssh.exe"
$ScpExe = Resolve-ToolPath -ToolName "scp.exe"

$excludeNames = @(
    ".git",
    "__pycache__",
    "runs",
    "outputs",
    "models",
    "results",
    "data",
    "logs",
    "_archive_cleanup_2026-04-24"
)

$existingItems = Get-ChildItem -LiteralPath $LocalRoot -Force |
    Where-Object { $excludeNames -notcontains $_.Name } |
    ForEach-Object { $_.FullName }

if (-not $existingItems) {
    throw "no project files found to sync"
}

$remoteTarget = "{0}@{1}" -f $User, $Server
$remoteDest = "{0}:{1}/" -f $remoteTarget, $RemoteRoot
$sshOptions = @(
    "-o", "ServerAliveInterval=20",
    "-o", "ServerAliveCountMax=3"
)

Write-Host "[sync] ssh=$SshExe"
Write-Host "[sync] scp=$ScpExe"
Write-Host ("[sync] local_items={0}" -f $existingItems.Count)
Write-Host "[sync] remote_root=$RemoteRoot"

Invoke-NativeCommand -FilePath $SshExe -Arguments @(
    $sshOptions +
    @("-p", "$Port", $remoteTarget, "mkdir -p $RemoteRoot")
)
Invoke-NativeCommand -FilePath $ScpExe -Arguments @(
    $sshOptions +
    @("-P", "$Port", "-r") +
    $existingItems +
    @($remoteDest)
)

Write-Host "[sync] completed"

if ($StartSystem) {
    Write-Host "[start] launching frontend inference service"
    $startCmd = "PROJECT_ROOT='$RemoteRoot' DEVICE='$Device' IMGSZ='$Imgsz' bash '$RemoteRoot/scripts/remote/autodl_start_system.sh'"
    Invoke-NativeCommand -FilePath $SshExe -Arguments @(
        $sshOptions +
        @("-p", "$Port", $remoteTarget, $startCmd)
    )
}
