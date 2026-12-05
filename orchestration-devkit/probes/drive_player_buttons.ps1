# Drive the SWF player's buttons and report what happened.
#
# Written as a file rather than a one-liner because every attempt to inline the Add-Type C# failed
# with a parsing error, and a command that never compiles reports "no change" for clicks that were
# never sent. That is exactly the fault this file exists to avoid: a measurement that cannot be true
# is a fault in the instrument.
#
# What it proves: whether a real mouse click (mouse_event, not PostMessage) on a bar button changes
# the file the player is showing. Keys are known to reach the window through PostMessage; this is
# about the mouse.

param(
    [string]$Player = "F:\Documents\systems_orchestration_manager\projects\swf-cell-runtime\swf-player.exe",
    [string]$Input_ = "F:\Documents\systems_orchestration_manager\projects\swf-cell-runtime\input",
    [string]$First = "157c7a71ae4a32cc785b623a13d61027.swf"
)

$ErrorActionPreference = "Stop"

Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;

public class Mouse {
    [DllImport("user32.dll", SetLastError=true)]
    public static extern bool SetCursorPos(int x, int y);

    [DllImport("user32.dll", SetLastError=true)]
    public static extern bool GetCursorPos(out POINT p);

    [DllImport("user32.dll", SetLastError=true)]
    public static extern bool ClientToScreen(IntPtr hWnd, ref POINT p);

    [DllImport("user32.dll", SetLastError=true)]
    public static extern bool PostMessage(IntPtr hWnd, uint msg, IntPtr wParam, IntPtr lParam);

    [DllImport("user32.dll", SetLastError=true)]
    public static extern void mouse_event(uint flags, uint dx, uint dy, uint data, IntPtr extra);

    [DllImport("user32.dll", SetLastError=true)]
    public static extern bool SetForegroundWindow(IntPtr hWnd);

    [DllImport("user32.dll", SetLastError=true)]
    public static extern uint GetWindowThreadProcessId(IntPtr hWnd, IntPtr pid);

    [DllImport("kernel32.dll", SetLastError=true)]
    public static extern uint GetCurrentThreadId();

    [DllImport("user32.dll", SetLastError=true)]
    public static extern bool AttachThreadInput(uint a, uint b, bool f);

    [DllImport("user32.dll", SetLastError=true)]
    public static extern bool BringWindowToTop(IntPtr hWnd);

    [StructLayout(LayoutKind.Sequential)]
    public struct POINT { public int X; public int Y; }
}
"@

$log = Join-Path $env:TEMP "swf-buttons.log"
if (Test-Path $log) { Remove-Item $log -Force }

$proc = Start-Process -FilePath $Player -ArgumentList (Join-Path $Input_ $First) `
    -RedirectStandardOutput $log -PassThru
Start-Sleep -Seconds 6

if (-not (Get-Process -Id $proc.Id -ErrorAction SilentlyContinue)) {
    Write-Output "REFUSED window-never-opened"
    exit 2
}

$h = (Get-Process -Id $proc.Id).MainWindowHandle
if ($h -eq 0) { Write-Output "REFUSED no-window-handle"; exit 2 }

# The client origin, because GetWindowRect includes the title bar and clicking there is clicking the
# caption, not the file bar. This cost two rounds: the first clicks landed in the title bar.
$origin = New-Object 'Mouse+POINT'
[Mouse]::ClientToScreen($h, [ref]$origin) | Out-Null
Write-Output "client origin: $($origin.X),$($origin.Y)"

# Force the window to the front the only way that works from a background process: attach to its
# input queue first. A plain SetForegroundWindow is refused when another app owns the foreground, and
# that refusal is not an error the click reports -- it just sends the clicks somewhere else.
$targetThread = [Mouse]::GetWindowThreadProcessId($h, [IntPtr]::Zero)
$myThread = [Mouse]::GetCurrentThreadId()
[Mouse]::AttachThreadInput($myThread, $targetThread, $true) | Out-Null
[Mouse]::BringWindowToTop($h) | Out-Null
$fg = [Mouse]::SetForegroundWindow($h)
[Mouse]::AttachThreadInput($myThread, $targetThread, $false) | Out-Null
Write-Output "foreground forced: $fg (after AttachThreadInput)"

function Current-File {
    $line = Get-Content $log -ErrorAction SilentlyContinue | Select-Object -Last 1
    if (-not $line) { return "" }
    if ($line -match '([0-9a-f]{32})\.swf') { return $matches[1] }
    return $line
}

$before = Current-File
Write-Output "before: $before"

# The bar is 30px tall at the top of the client area. The buttons in order are
# Open, <<, >>, Play/Pause, Step, Restart, then the flexible label.
$results = @()
foreach ($x in 25, 70, 115, 165, 215, 265) {
    # Move AWAY and back: gpui fires a click only when the hitbox `is_hovered` at mouse-up, and hover
    # state comes from a WM_MOUSEMOVE that populates the hit test. Teleporting straight onto the button
    # and clicking leaves the hit test stale, so the click is discarded even though Windows delivered it.
    [Mouse]::SetCursorPos($origin.X + $x, $origin.Y + 200) | Out-Null
    Start-Sleep -Milliseconds 150
    [Mouse]::SetCursorPos($origin.X + $x, $origin.Y + 15) | Out-Null
    Start-Sleep -Milliseconds 150
    [Mouse]::SetCursorPos($origin.X + $x, $origin.Y + 16) | Out-Null
    Start-Sleep -Milliseconds 250
    # A real click, so Windows itself generates the messages a hardware click would.
    [Mouse]::mouse_event(0x0002, 0, 0, 0, [IntPtr]::Zero)   # left down
    Start-Sleep -Milliseconds 60
    [Mouse]::mouse_event(0x0004, 0, 0, 0, [IntPtr]::Zero)   # left up
    Start-Sleep -Milliseconds 700
    $now = Current-File
    $changed = $now -ne $before
    $results += [pscustomobject]@{ X = $x; File = $now; Changed = $changed }
    if ($changed) { $before = $now }
}

$results | ForEach-Object {
    Write-Output ("  x={0,3}  {1}  {2}" -f $_.X, $_.File, $(if ($_.Changed) { "CHANGED" } else { "" }))
}

$anyChange = ($results | Where-Object { $_.Changed }).Count -gt 0
Write-Output ""
if ($anyChange) {
    Write-Output "HELD: a mouse click on the bar changed the file"
} else {
    Write-Output "REFUSED: no bar button responded to a real mouse click"
}

Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue
