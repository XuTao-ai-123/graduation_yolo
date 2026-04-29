param(
    [ValidateSet("start", "status", "restart")]
    [string]$Action = "status",
    [ValidateSet("all", "images", "others")]
    [string]$Target = "all",
    [string]$DataRoot = "D:\Z\data"
)

$ErrorActionPreference = "Stop"

$imagesUrl = "https://drive.google.com/drive/folders/1ts_Jl91FlhliurzIOxx6DP2qChCGLDBj"
$othersUrl = "https://drive.google.com/drive/folders/1SIwevcFfHXDIqlPcJEidAkAQ8AC-mW7g"

function Get-GdownPath {
    $cmd = Get-Command gdown -ErrorAction SilentlyContinue
    if (-not $cmd) {
        throw "gdown is not installed or not in PATH."
    }
    return $cmd.Source
}

function Get-DownloadState {
    param(
        [string]$Root
    )

    $targets = @(
        (Join-Path $Root "WaterScenes_probe"),
        (Join-Path $Root "WaterScenes_others_probe")
    )

    foreach ($target in $targets) {
        if (Test-Path $target) {
            Get-ChildItem -Recurse -Force $target |
                Select-Object FullName, Length, LastWriteTime
        }
    }
}

function Start-LoopWorker {
    param(
        [string]$GdownPath,
        [string]$Url,
        [string]$OutputRoot,
        [string]$LogBase
    )

    New-Item -ItemType Directory -Force -Path $OutputRoot | Out-Null
    $logDir = Join-Path $DataRoot "download_logs"
    $workerDir = Join-Path $DataRoot "download_workers"
    New-Item -ItemType Directory -Force -Path $logDir | Out-Null
    New-Item -ItemType Directory -Force -Path $workerDir | Out-Null

    $stdout = Join-Path $logDir "$LogBase.out.log"
    $stderr = Join-Path $logDir "$LogBase.err.log"
    $worker = Join-Path $workerDir "$LogBase.ps1"

    $workerContent = @"
\$ErrorActionPreference = 'Continue'
\$gdown = '$($GdownPath -replace "'", "''")'
\$url = '$($Url -replace "'", "''")'
\$outputRoot = '$($OutputRoot -replace "'", "''")'

while (\$true) {
    & \$gdown --folder -c \$url -O "\$outputRoot\"
    \$code = \$LASTEXITCODE
    Write-Host "[loop] exit=\$code time=$([DateTime]::Now.ToString('yyyy-MM-dd HH:mm:ss'))"
    if (\$code -eq 0) {
        break
    }
    Start-Sleep -Seconds 10
}
"@

    Set-Content -Path $worker -Value $workerContent -Encoding ASCII

    Start-Process `
        -FilePath "powershell.exe" `
        -ArgumentList @("-ExecutionPolicy", "Bypass", "-File", $worker) `
        -WorkingDirectory $DataRoot `
        -WindowStyle Hidden `
        -RedirectStandardOutput $stdout `
        -RedirectStandardError $stderr `
        -PassThru
}

function Start-Targets {
    param(
        [string]$Which
    )

    $gdown = Get-GdownPath
    $started = @()

    if ($Which -in @("all", "images")) {
        $started += Start-LoopWorker `
            -GdownPath $gdown `
            -Url $imagesUrl `
            -OutputRoot (Join-Path $DataRoot "WaterScenes_probe") `
            -LogBase "waterscenes_images"
    }

    if ($Which -in @("all", "others")) {
        $started += Start-LoopWorker `
            -GdownPath $gdown `
            -Url $othersUrl `
            -OutputRoot (Join-Path $DataRoot "WaterScenes_others_probe") `
            -LogBase "waterscenes_others"
    }

    return $started
}

switch ($Action) {
    "start" {
        $started = Start-Targets -Which $Target
        foreach ($proc in $started) {
            Write-Host "[start] pid=$($proc.Id)"
        }
        Write-Host "[start] use: powershell -ExecutionPolicy Bypass -File scripts\data\download_waterscenes.ps1 -Action status"
    }
    "restart" {
        if ($Target -eq "all") {
            Get-Process | Where-Object {
                $_.ProcessName -match "gdown|python"
            } | Stop-Process -Force -ErrorAction SilentlyContinue
        }

        $started = Start-Targets -Which $Target
        foreach ($proc in $started) {
            Write-Host "[restart] pid=$($proc.Id)"
        }
    }
    "status" {
        Write-Host "[processes]"
        Get-Process | Where-Object { $_.ProcessName -match "gdown|python" } |
            Select-Object ProcessName, Id, StartTime, Path

        Write-Host ""
        Write-Host "[files]"
        Get-DownloadState -Root $DataRoot

        $logDir = Join-Path $DataRoot "download_logs"
        if (Test-Path $logDir) {
            Write-Host ""
            Write-Host "[logs]"
            Get-ChildItem $logDir | Select-Object Name, Length, LastWriteTime
        }
    }
}
