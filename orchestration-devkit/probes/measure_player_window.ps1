# Measure the SWF player's real window size for a movie bigger than the screen.
#
# Written as a file because every inline `Add-Type` in a PowerShell one-liner failed to compile, and a
# failed Add-Type makes `New-Object` throw, which the caller then reads as a 0x0 window and reports
# as "capped". That is a false pass produced by a broken instrument, which is the exact fault this
# project keeps finding.

param(
    [string]$Player = "F:\Documents\systems_orchestration_manager\projects\swf-cell-runtime\swf-player.exe",
    [string]$Movie  = "F:\Documents\systems_orchestration_manager\projects\swf-cell-runtime\input\2bb0165d905cc6d01fa4587c7979c3f9.swf",
    [int]$ScreenW = 1024,
    [int]$ScreenH = 768
)

$ErrorActionPreference = "Stop"

Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public class Win {
    [DllImport("user32.dll", SetLastError=true)]
    public static extern bool GetWindowRect(IntPtr hWnd, out RECT r);

    [DllImport("user32.dll", SetLastError=true)]
    public static extern bool GetClientRect(IntPtr hWnd, out RECT r);

    [StructLayout(LayoutKind.Sequential)]
    public struct RECT { public int Left, Top, Right, Bottom; }
}
"@

# A stale executable is the eighth way to get a false reading. A copy to the project can silently
# FAIL because a running player still holds the file, and the probe then measures the PREVIOUS
# build -- which is exactly what happened once here and made a real fix look like a no-op. Print
# both timestamps and copy only when the devkit build is genuinely newer.
$built = Join-Path $PSScriptRoot "..\target-lattice\release\swf-player.exe"
if (Test-Path $built) {
    $builtTime = (Get-Item $built).LastWriteTime
    $hereTime = (Get-Item $Player).LastWriteTime
    Write-Output ("built: {0}   here: {1}" -f $builtTime.ToString("HH:mm:ss"), $hereTime.ToString("HH:mm:ss"))
    if ($builtTime -gt $hereTime) {
        Get-Process -Name "swf-player" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
        Start-Sleep -Milliseconds 400
        Copy-Item $built $Player -Force
        Write-Output "copied the newer build"
    }
}

$proc = Start-Process -FilePath $Player -ArgumentList $Movie -PassThru
Start-Sleep -Seconds 8

$live = Get-Process -Id $proc.Id -ErrorAction SilentlyContinue
if (-not $live) { Write-Output "REFUSED window-exited"; exit 2 }

$h = $live.MainWindowHandle
if ($h -eq 0) { Write-Output "REFUSED no-window-handle"; exit 2 }

$outer = New-Object 'Win+RECT'
if (-not [Win]::GetWindowRect($h, [ref]$outer)) {
    Write-Output "REFUSED GetWindowRect failed with error $([System.Runtime.InteropServices.Marshal]::GetLastWin32Error())"
    Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue
    exit 2
}
$inner = New-Object 'Win+RECT'
[Win]::GetClientRect($h, [ref]$inner) | Out-Null

$ow = $outer.Right - $outer.Left
$oh = $outer.Bottom - $outer.Top
$iw = $inner.Right - $inner.Left
$ih = $inner.Bottom - $inner.Top

Write-Output "window outer: ${ow}x${oh}"
Write-Output "window client: ${iw}x${ih}"
Write-Output "screen: ${ScreenW}x${ScreenH}"

# The movie is 1200x1215. A window that fits the screen proves the cap works.
if ($ow -le $ScreenW -and $oh -le $ScreenH) {
    Write-Output "HELD: the window for a 1200x1215 movie fits inside ${ScreenW}x${ScreenH}"
} else {
    Write-Output "REFUSED: the window is larger than the screen, so the movie cannot be seen in full"
}

Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue
