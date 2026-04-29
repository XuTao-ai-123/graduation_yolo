param(
    [string]$Server = "connect.westc.seetacloud.com",
    [int]$Port = 17862,
    [string]$User = "root",
    [string]$KeyPath = "$env:USERPROFILE\.ssh\autodl_graduation_ed25519",
    [string]$LocalRoot = "D:\Z\graduation_yolo",
    [string]$RemoteRoot = "/root/autodl-tmp/graduation_yolo",
    [string]$RemoteSnapshotRoot = "/root/autodl-fs/graduation_snapshots",
    [string[]]$RunNames = @(
        "yolov8n_base3",
        "yolov8n_eca_neck3",
        "yolov8n_ca_neck",
        "yolov8n_cbam_neck",
        "yolov8n_varifocal3",
        "yolov8n_cbam_neck_bifpn",
        "yolov5s_baseline2",
        "yolov8s_baseline2"
    ),
    [switch]$FromSnapshots,
    [switch]$Refresh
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

function New-LocalDirectory {
    param([Parameter(Mandatory = $true)][string]$Path)
    if (-not (Test-Path -LiteralPath $Path)) {
        New-Item -ItemType Directory -Path $Path | Out-Null
    }
}

function Test-RemotePath {
    param(
        [Parameter(Mandatory = $true)][string]$RemotePath
    )

    & $SshExe @SshBaseArgs "test -e '$RemotePath'"
    return $LASTEXITCODE -eq 0
}

$SshExe = Resolve-ToolPath -ToolName "ssh.exe"
$ScpExe = Resolve-ToolPath -ToolName "scp.exe"
$RemoteTarget = "{0}@{1}" -f $User, $Server
$SshBaseArgs = @(
    "-o", "ServerAliveInterval=20",
    "-o", "ServerAliveCountMax=3",
    "-p", "$Port"
)
if ($KeyPath -and (Test-Path -LiteralPath $KeyPath)) {
    $SshBaseArgs += @("-i", $KeyPath)
}
$SshBaseArgs += @($RemoteTarget)

$ScpBaseArgs = @(
    "-o", "ServerAliveInterval=20",
    "-o", "ServerAliveCountMax=3",
    "-P", "$Port"
)
if ($KeyPath -and (Test-Path -LiteralPath $KeyPath)) {
    $ScpBaseArgs += @("-i", $KeyPath)
}

$LocalRoot = (Resolve-Path -LiteralPath $LocalRoot).Path
$LocalRunsRoot = Join-Path $LocalRoot "models"
$LocalOutputsRoot = Join-Path $LocalRoot "results"
$LocalIncomingRoot = Join-Path $LocalRoot "results\incoming"

New-LocalDirectory -Path (Join-Path $LocalRunsRoot "core")
New-LocalDirectory -Path (Join-Path $LocalRunsRoot "baselines")
New-LocalDirectory -Path (Join-Path $LocalRunsRoot "ablation")
New-LocalDirectory -Path $LocalOutputsRoot
New-LocalDirectory -Path $LocalIncomingRoot

Write-Host "[fetch] ssh=$SshExe"
Write-Host "[fetch] scp=$ScpExe"
Write-Host "[fetch] key=$KeyPath"
Write-Host "[fetch] remote=$RemoteTarget"
Write-Host "[fetch] remote_root=$RemoteRoot"
Write-Host "[fetch] local_root=$LocalRoot"

foreach ($runName in $RunNames) {
    $localRootName = "core"
    if ($runName -eq "yolov5s_baseline2" -or $runName -eq "yolov8s_baseline2") {
        $localRootName = "baselines"
    }
    elseif ($runName -eq "yolov8n_varifocal3") {
        $localRootName = "ablation"
    }

    $localRun = Join-Path (Join-Path $LocalRunsRoot $localRootName) $runName

    $remoteRunCandidates = @(
        "$RemoteRoot/runs/detect/models/$localRootName/$runName",
        "$RemoteRoot/models/$localRootName/$runName",
        "$RemoteRoot/models/auxiliary/$runName"
    )
    if ($localRootName -eq "baselines") {
        $remoteRunCandidates += "$RemoteRoot/models/baselines/$runName"
    }
    elseif ($localRootName -eq "ablation") {
        $remoteRunCandidates += "$RemoteRoot/models/ablation/$runName"
    }
    else {
        $remoteRunCandidates += "$RemoteRoot/models/core/$runName"
    }

    $remoteRun = $null
    foreach ($candidate in $remoteRunCandidates) {
        if (Test-RemotePath -RemotePath $candidate) {
            $remoteRun = $candidate
            break
        }
    }

    if ($remoteRun) {
        Write-Host "[fetch] run: $runName"
        New-LocalDirectory -Path $localRun
        $remoteSrc = "{0}:{1}/*" -f $RemoteTarget, $remoteRun
        Invoke-NativeCommand -FilePath $ScpExe -Arguments @(
            $ScpBaseArgs +
            @(
            "-r",
            $remoteSrc,
            "$localRun\"
            )
        )
    }
    else {
        Write-Host "[fetch] skip missing run: $runName"
    }
}

$remoteOutputFiles = @(
    "$RemoteRoot/results/tables/experiment_summary.csv",
    "$RemoteRoot/results/tables/local_evidence_status.md"
)

foreach ($remoteFile in $remoteOutputFiles) {
    if (Test-RemotePath -RemotePath $remoteFile) {
        Write-Host "[fetch] output file: $remoteFile"
        $remoteSrc = "{0}:{1}" -f $RemoteTarget, $remoteFile
        Invoke-NativeCommand -FilePath $ScpExe -Arguments @(
            $ScpBaseArgs +
            @(
            $remoteSrc,
            "$LocalOutputsRoot\"
            )
        )
    }
}

if (Test-RemotePath -RemotePath "$RemoteRoot/results/comparisons") {
    Write-Host "[fetch] comparison markdown files"
    & $ScpExe @(
        $ScpBaseArgs +
        @(
        ("{0}:{1}/results/comparisons/compare_*.md" -f $RemoteTarget, $RemoteRoot),
        "$LocalOutputsRoot\"
        )
    )
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[fetch] no remote compare_*.md files copied"
    }
}

if ($FromSnapshots) {
    if (Test-RemotePath -RemotePath $RemoteSnapshotRoot) {
        $snapshotDst = Join-Path $LocalIncomingRoot "graduation_snapshots"
        New-LocalDirectory -Path $snapshotDst
        Write-Host "[fetch] snapshot archives"
        & $ScpExe @(
            $ScpBaseArgs +
            @(
            "-r",
            ("{0}:{1}/*.tar.gz" -f $RemoteTarget, $RemoteSnapshotRoot),
            "$snapshotDst\"
            )
        )
        if ($LASTEXITCODE -ne 0) {
            Write-Host "[fetch] no snapshot archives copied"
        }
    }
}

if ($Refresh) {
    Write-Host "[fetch] refresh local evidence"
    Invoke-NativeCommand -FilePath "python" -Arguments @(
            "scripts\eval\refresh_local_evidence.py",
            "--project-root",
            $LocalRoot
    )
}

Write-Host "[fetch] completed"
