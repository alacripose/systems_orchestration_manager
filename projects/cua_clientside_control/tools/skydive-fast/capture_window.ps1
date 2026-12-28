param(
    [string]$TitleContains = 'Skydive shared surface',
    [Parameter(Mandatory = $true)][string]$OutputPath,
    [int]$ProcessIdFilter = 0
)
# Capture one real desktop window to a PNG. This reads the visible screen, so the window must
# be on screen (not headless). Prints one JSON line: found, title, pid, rect, output.
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class WinCap {
    [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left; public int Top; public int Right; public int Bottom; }
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT rect);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
}
"@
$proc = Get-Process msedge -ErrorAction SilentlyContinue | Where-Object {
    $_.MainWindowHandle -ne 0 -and $_.MainWindowTitle -like "*$TitleContains*" -and ($ProcessIdFilter -eq 0 -or $_.Id -eq $ProcessIdFilter)
} | Select-Object -First 1
if (-not $proc) {
    Write-Output (@{ found = $false; title_contains = $TitleContains; output = $OutputPath } | ConvertTo-Json -Compress)
    exit 1
}
$h = $proc.MainWindowHandle
[void][WinCap]::ShowWindow($h, 9)
[void][WinCap]::SetForegroundWindow($h)
Start-Sleep -Milliseconds 500
$rect = New-Object WinCap+RECT
[void][WinCap]::GetWindowRect($h, [ref]$rect)
$w = $rect.Right - $rect.Left
$ht = $rect.Bottom - $rect.Top
if ($w -le 0 -or $ht -le 0) {
    Write-Output (@{ found = $false; title_contains = $TitleContains; reason = 'empty-rect'; output = $OutputPath } | ConvertTo-Json -Compress)
    exit 1
}
$dir = Split-Path -Parent $OutputPath
if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
$bmp = New-Object System.Drawing.Bitmap $w, $ht
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($rect.Left, $rect.Top, 0, 0, (New-Object System.Drawing.Size $w, $ht))
$bmp.Save($OutputPath, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$bmp.Dispose()
Write-Output (@{ found = $true; title = $proc.MainWindowTitle; pid = $proc.Id; rect = @($rect.Left, $rect.Top, $w, $ht); output = $OutputPath } | ConvertTo-Json -Compress)
