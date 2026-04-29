param(
    [string]$Server = "connect.westc.seetacloud.com",
    [int]$Port = 17862,
    [string]$User = "root",
    [string]$LocalDataRoot = "D:\Z\data\yolo_format_v5",
    [string]$RemoteDataRoot = "/root/autodl-tmp/data/yolo_format_v5"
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

if (-not (Test-Path (Join-Path $LocalDataRoot "dataset.yaml"))) {
    throw "dataset.yaml not found under $LocalDataRoot"
}

$SshExe = Resolve-ToolPath -ToolName "ssh.exe"
$ScpExe = Resolve-ToolPath -ToolName "scp.exe"
$remoteTarget = "{0}@{1}" -f $User, $Server
$remoteDest = "{0}:{1}/" -f $remoteTarget, $RemoteDataRoot
$sshOptions = @(
    "-o", "ServerAliveInterval=20",
    "-o", "ServerAliveCountMax=3"
)

Write-Host "[sync-data] local=$LocalDataRoot"
Write-Host "[sync-data] remote=$RemoteDataRoot"

Invoke-NativeCommand -FilePath $SshExe -Arguments @(
    $sshOptions +
    @("-p", "$Port", $remoteTarget, "mkdir -p $RemoteDataRoot")
)

Invoke-NativeCommand -FilePath $ScpExe -Arguments @(
    $sshOptions +
    @("-P", "$Port", "-r") +
    @(
        (Join-Path $LocalDataRoot "dataset.yaml"),
        (Join-Path $LocalDataRoot "FIVE_CLASS_SUMMARY.md"),
        (Join-Path $LocalDataRoot "train"),
        (Join-Path $LocalDataRoot "val"),
        (Join-Path $LocalDataRoot "test")
    ) +
    @($remoteDest)
)

$remoteCheck = @"
bash -lc 'PYBIN=$$(if [ -x /root/miniconda3/bin/python ]; then echo /root/miniconda3/bin/python; elif command -v python >/dev/null 2>&1; then command -v python; elif command -v python3 >/dev/null 2>&1; then command -v python3; else echo ""; fi); find "$RemoteDataRoot" -maxdepth 2 -type d | sort | head -n 20 && "$$PYBIN" "/root/autodl-tmp/graduation_yolo/scripts/data/analyze_dataset.py" --data "$RemoteDataRoot/dataset.yaml" --sample-images 5'
"@

Invoke-NativeCommand -FilePath $SshExe -Arguments @(
    $sshOptions +
    @("-p", "$Port", $remoteTarget, $remoteCheck.Trim())
)

Write-Host "[sync-data] completed"
