$ErrorActionPreference = "Continue"
$out = "F:\Documents\systems_orchestration_manager\lives\wick\window-watch-0056.json"
Add-Type @"
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Text;
public class WinWatch {
  public delegate bool EnumProc(IntPtr hWnd, IntPtr lParam);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr lParam);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr hWnd, StringBuilder sb, int max);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetClassName(IntPtr hWnd, StringBuilder sb, int max);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint pid);
  public static List<string> Visible() {
    var rows = new List<string>();
    EnumWindows((h, l) => {
      if (!IsWindowVisible(h)) return true;
      var t = new StringBuilder(256); GetWindowText(h, t, 256);
      var c = new StringBuilder(256); GetClassName(h, c, 256);
      uint pid; GetWindowThreadProcessId(h, out pid);
      rows.Add(h.ToInt64() + "|" + pid + "|" + c.ToString() + "|" + t.ToString());
      return true;
    }, IntPtr.Zero);
    return rows;
  }
}
"@
function Snap {
  $list = @()
  foreach ($r in [WinWatch]::Visible()) {
    $p = $r.Split("|", 4)
    $proc = ""
    try { $proc = (Get-Process -Id ([int]$p[1]) -ErrorAction Stop).ProcessName } catch {}
    $list += [pscustomobject]@{ hwnd = $p[0]; pid = [int]$p[1]; proc = $proc; cls = $p[2]; title = $p[3] }
  }
  return $list
}
$before = Snap
$infoBefore = Get-ScheduledTaskInfo -TaskName "Ruan-desk-stream-8842"
$startedAt = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
Start-ScheduledTask -TaskName "Ruan-desk-stream-8842"
$new = @{}
$seenWscript = $false
for ($i = 0; $i -lt 80; $i++) {
  Start-Sleep -Milliseconds 100
  $now = Snap
  foreach ($w in $now) {
    if ($w.proc -match "wscript|cmd") { $seenWscript = $true }
    if ($before.hwnd -notcontains $w.hwnd) { $new[$w.hwnd] = $w }
  }
}
$infoAfter = Get-ScheduledTaskInfo -TaskName "Ruan-desk-stream-8842"
$task = Get-ScheduledTask -TaskName "Ruan-desk-stream-8842"
$result = [pscustomobject]@{
  started_at = $startedAt
  task_state = [string]$task.State
  last_run_before = [string]$infoBefore.LastRunTime
  last_run_after = [string]$infoAfter.LastRunTime
  last_result_after = [int]$infoAfter.LastTaskResult
  before_visible_count = $before.Count
  new_visible_windows = @($new.Values)
  saw_wscript_or_cmd_process = $seenWscript
}
$result | ConvertTo-Json -Depth 5 | Set-Content -Path $out -Encoding UTF8
$result | ConvertTo-Json -Depth 5
