param(
    [string]$Server = "connect.westc.seetacloud.com",
    [int]$Port = 17862,
    [string]$User = "root",
    [string]$KeyPath = "$env:USERPROFILE\.ssh\autodl_graduation_ed25519",
    [string]$RemoteRoot = "/root/autodl-tmp/graduation_yolo",
    [int]$PollSec = 300,
    [string]$WaitRun = "yolov8n_cbam_neck",
    [string]$WaitProject = "models/core",
    [string]$NextStage = "stage4_bifpn",
    [string]$NextRun = "yolov8n_cbam_neck_bifpn",
    [string]$NextProject = "models/core",
    [string]$NextPolicy = "if_wait_run_viable",
    [double]$MinWaitMap95 = 0.60,
    [switch]$StartSystem
)

$ErrorActionPreference = "Stop"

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
        if ($candidate -and (Test-Path $candidate)) {
            return $candidate
        }
    }

    throw "tool not found: $ToolName"
}

$SshExe = Resolve-ToolPath -ToolName "ssh.exe"
$RemoteTarget = "{0}@{1}" -f $User, $Server
$StartSystemValue = if ($StartSystem) { "1" } else { "0" }

$sshArgs = @(
    "-o", "ServerAliveInterval=20",
    "-o", "ServerAliveCountMax=3",
    "-p", "$Port"
)
if ($KeyPath -and (Test-Path -LiteralPath $KeyPath)) {
    $sshArgs += @("-i", $KeyPath)
}

$remoteCommand = @"
cd $RemoteRoot
mkdir -p results/logs
chmod +x scripts/remote/autodl_autopilot.sh
nohup env POLL_SEC='$PollSec' WAIT_RUN='$WaitRun' WAIT_PROJECT='$WaitProject' NEXT_STAGE='$NextStage' NEXT_RUN='$NextRun' NEXT_PROJECT='$NextProject' NEXT_POLICY='$NextPolicy' MIN_WAIT_MAP95='$MinWaitMap95' START_SYSTEM='$StartSystemValue' bash scripts/remote/autodl_autopilot.sh > results/logs/autopilot.out 2>&1 < /dev/null &
echo [autopilot] started
tail -n 20 results/logs/autopilot.out 2>/dev/null || true
"@

& $SshExe @($sshArgs + @($RemoteTarget, $remoteCommand))
if ($LASTEXITCODE -ne 0) {
    throw "command failed ($LASTEXITCODE): ssh autopilot start"
}
