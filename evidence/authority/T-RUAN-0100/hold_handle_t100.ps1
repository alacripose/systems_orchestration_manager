param(
    [Parameter(Mandatory = $true)][string]$Path,
    [Parameter(Mandatory = $true)][int]$HoldMs,
    [Parameter(Mandatory = $true)][string]$ReadyPath,
    [string]$StartPath = ''
)
$fs = [System.IO.File]::Open($Path, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::Read)
[System.IO.File]::WriteAllText($ReadyPath, 'held')
if ($StartPath -ne '') {
    while (-not (Test-Path -LiteralPath $StartPath)) { Start-Sleep -Milliseconds 5 }
}
Start-Sleep -Milliseconds $HoldMs
$fs.Close()
$fs.Dispose()
