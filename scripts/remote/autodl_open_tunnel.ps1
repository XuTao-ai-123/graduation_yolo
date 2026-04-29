param(
    [string]$Server = "connect.westc.seetacloud.com",
    [int]$Port = 17862,
    [string]$User = "root",
    [int]$LocalPort = 8090,
    [int]$RemotePort = 8090
)

$ErrorActionPreference = "Stop"

function Resolve-SshExe {
    $candidates = @(
        (Get-Command ssh.exe -ErrorAction SilentlyContinue).Source,
        (Join-Path $env:WINDIR "System32\OpenSSH\ssh.exe"),
        (Join-Path $env:WINDIR "Sysnative\OpenSSH\ssh.exe")
    ) | Where-Object { $_ } | Select-Object -Unique

    foreach ($candidate in $candidates) {
        if (Test-Path $candidate) {
            return $candidate
        }
    }

    throw "tool not found: ssh.exe"
}

$SshExe = Resolve-SshExe
$remoteTarget = "{0}@{1}" -f $User, $Server

Write-Host "[tunnel] ssh=$SshExe"
Write-Host "[tunnel] open http://127.0.0.1:$LocalPort"

& $SshExe -o ExitOnForwardFailure=yes -N -L ("{0}:127.0.0.1:{1}" -f $LocalPort, $RemotePort) -p $Port $remoteTarget
