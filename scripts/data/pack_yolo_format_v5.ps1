param(
    [string]$SourceRoot = "D:\Z\data\yolo_format_v5",
    [string]$OutputDir = "D:\Z\data\archives",
    [string]$ArchiveName = "yolo_format_v5.zip"
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $SourceRoot)) {
    throw "source root not found: $SourceRoot"
}

if (-not (Test-Path (Join-Path $SourceRoot "dataset.yaml"))) {
    throw "dataset.yaml not found under: $SourceRoot"
}

New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null
$archivePath = Join-Path $OutputDir $ArchiveName

if (Test-Path $archivePath) {
    Remove-Item -LiteralPath $archivePath -Force
}

Write-Host "[pack] source=$SourceRoot"
Write-Host "[pack] output=$archivePath"

Compress-Archive -Path (Join-Path $SourceRoot "*") -DestinationPath $archivePath -CompressionLevel Optimal

$item = Get-Item $archivePath
Write-Host ("[pack] done size_gb={0}" -f [math]::Round($item.Length / 1GB, 2))
Write-Host "[pack] archive=$archivePath"
