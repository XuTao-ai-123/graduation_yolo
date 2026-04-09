Set-Location $PSScriptRoot
Write-Host "Preview server starting..."
Write-Host "The preview script will choose an available local port automatically."
python .\serve_local.py
