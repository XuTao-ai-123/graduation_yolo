param(
    [string]$Server = "connect.westc.seetacloud.com",
    [int]$Port = 17862,
    [string]$User = "root",
    [string]$KeyPath = "$env:USERPROFILE\.ssh\autodl_graduation_ed25519"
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

function Convert-To-ShellSingleQuoted {
    param([Parameter(Mandatory = $true)][string]$Value)
    return "'" + ($Value -replace "'", "'\''") + "'"
}

$SshExe = Resolve-ToolPath -ToolName "ssh.exe"
$SshKeygenExe = Resolve-ToolPath -ToolName "ssh-keygen.exe"
$SshDir = Split-Path -Parent $KeyPath
$PubKeyPath = "$KeyPath.pub"

if (-not (Test-Path -LiteralPath $SshDir)) {
    New-Item -ItemType Directory -Path $SshDir | Out-Null
}

if (-not (Test-Path -LiteralPath $KeyPath)) {
    Write-Host "[key] generating $KeyPath"
    Invoke-NativeCommand -FilePath $SshKeygenExe -Arguments @(
        "-t", "ed25519",
        "-f", $KeyPath,
        "-N", '""',
        "-C", "graduation_yolo_autodl"
    )
}
else {
    Write-Host "[key] existing key: $KeyPath"
}

if (-not (Test-Path -LiteralPath $PubKeyPath)) {
    throw "public key not found: $PubKeyPath"
}

$publicKey = (Get-Content -LiteralPath $PubKeyPath -Raw).Trim()
if (-not $publicKey) {
    throw "public key is empty: $PubKeyPath"
}

$quotedPublicKey = Convert-To-ShellSingleQuoted -Value $publicKey
$remoteCommand = @"
mkdir -p ~/.ssh
chmod 700 ~/.ssh
touch ~/.ssh/authorized_keys
grep -qxF $quotedPublicKey ~/.ssh/authorized_keys || printf '%s\n' $quotedPublicKey >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
echo '[key] installed'
"@

$remoteTarget = "{0}@{1}" -f $User, $Server
Write-Host "[key] installing public key on $remoteTarget"
Write-Host "[key] AutoDL will ask for password once if the key is not installed yet."

Invoke-NativeCommand -FilePath $SshExe -Arguments @(
    "-p", "$Port",
    $remoteTarget,
    $remoteCommand
)

Write-Host "[key] testing passwordless login"
Invoke-NativeCommand -FilePath $SshExe -Arguments @(
    "-i", $KeyPath,
    "-o", "BatchMode=yes",
    "-o", "ConnectTimeout=10",
    "-p", "$Port",
    $remoteTarget,
    "echo autodl_key_ok && hostname && pwd"
)

Write-Host "[key] completed"
Write-Host "[key] future SSH command:"
Write-Host "ssh -i `"$KeyPath`" -p $Port $remoteTarget"
