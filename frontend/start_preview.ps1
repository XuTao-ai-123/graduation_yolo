$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
  Write-Error "Python 未安装或未加入 PATH。"
}

Write-Host "[frontend] 启动本地预览服务..." -ForegroundColor Cyan
python .\serve_local.py --open
