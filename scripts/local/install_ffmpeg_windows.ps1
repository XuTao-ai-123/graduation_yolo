param(
    [string]$Url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
)

$ErrorActionPreference = "Stop"

$ProjectRoot = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$ToolsDir = Join-Path $ProjectRoot "tools"
$FfmpegDir = Join-Path $ToolsDir "ffmpeg"
$BinDir = Join-Path $FfmpegDir "bin"
$FfmpegExe = Join-Path $BinDir "ffmpeg.exe"
$Archive = Join-Path $ToolsDir "ffmpeg-release-essentials.zip"
$DownloadArchive = Join-Path $ToolsDir "ffmpeg-release-essentials.download.zip"
$ExtractDir = Join-Path $ToolsDir "ffmpeg_extract"

if (Test-Path $FfmpegExe) {
    Write-Host "[ffmpeg] already installed: $FfmpegExe"
    & $FfmpegExe -version | Select-Object -First 1
    exit 0
}

New-Item -ItemType Directory -Force -Path $ToolsDir | Out-Null

Write-Host "[ffmpeg] downloading..."
Remove-Item -LiteralPath $DownloadArchive -Force -ErrorAction SilentlyContinue
Invoke-WebRequest -Uri $Url -OutFile $DownloadArchive
Move-Item -LiteralPath $DownloadArchive -Destination $Archive -Force

if (Test-Path $ExtractDir) {
    Remove-Item -LiteralPath $ExtractDir -Recurse -Force
}
New-Item -ItemType Directory -Force -Path $ExtractDir | Out-Null

Write-Host "[ffmpeg] extracting..."
Expand-Archive -Path $Archive -DestinationPath $ExtractDir -Force

$ExtractedExe = Get-ChildItem -Path $ExtractDir -Recurse -Filter "ffmpeg.exe" | Select-Object -First 1
if (-not $ExtractedExe) {
    throw "ffmpeg.exe was not found in the downloaded archive."
}

$ExtractedRoot = $ExtractedExe.Directory.Parent.FullName
if (Test-Path $FfmpegDir) {
    Remove-Item -LiteralPath $FfmpegDir -Recurse -Force
}
Move-Item -LiteralPath $ExtractedRoot -Destination $FfmpegDir

Remove-Item -LiteralPath $ExtractDir -Recurse -Force
Remove-Item -LiteralPath $Archive -Force

Write-Host "[ffmpeg] installed: $FfmpegExe"
& $FfmpegExe -version | Select-Object -First 1
