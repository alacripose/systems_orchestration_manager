param([Parameter(Mandatory = $true)][int]$ProcessIdFilter)
# Kept probe helper: accept the client-certificate picker in our own throwaway Edge window.
# family-desk-client is the only offered certificate and OK is the focused default button.
# We focus the picker row, press Space to select it, then Enter to click OK.
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class EdgeDialogKey {
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr hWnd, uint msg, IntPtr wParam, IntPtr lParam);
    [DllImport("user32.dll")] public static extern uint MapVirtualKey(uint code, uint mapType);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
}
"@
$proc = Get-Process msedge -ErrorAction SilentlyContinue | Where-Object { $_.Id -eq $ProcessIdFilter -and $_.MainWindowHandle -ne 0 } | Select-Object -First 1
if (-not $proc) { Write-Output (@{ confirmed = $false; reason = 'window-absent'; pid = $ProcessIdFilter } | ConvertTo-Json -Compress); exit 1 }
$root = [System.Windows.Automation.AutomationElement]::FromHandle($proc.MainWindowHandle)
$winCond = New-Object System.Windows.Automation.AndCondition(
    (New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty, [System.Windows.Automation.ControlType]::Window)),
    (New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::NameProperty, 'Select a certificate for authentication')))
$dlg = $root.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $winCond)
if (-not $dlg) { Write-Output (@{ confirmed = $false; reason = 'picker-absent'; pid = $proc.Id } | ConvertTo-Json -Compress); exit 1 }
$listCond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ClassNameProperty, 'EdgeCertPickerRow')
$list = $root.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $listCond)
[void][EdgeDialogKey]::ShowWindow($proc.MainWindowHandle, 9)
[void][EdgeDialogKey]::SetForegroundWindow($proc.MainWindowHandle)
Start-Sleep -Milliseconds 300
if ($list) { try { $list.SetFocus() } catch {} }
Start-Sleep -Milliseconds 250
$fg = [EdgeDialogKey]::GetForegroundWindow()
if ($fg -eq $proc.MainWindowHandle) {
    # Space selects the row; Enter activates the focused OK button.
    [EdgeDialogKey]::keybd_event(0x20, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 60; [EdgeDialogKey]::keybd_event(0x20, 0, 2, [UIntPtr]::Zero)
    Start-Sleep -Milliseconds 300
    [EdgeDialogKey]::keybd_event(0x0D, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 60; [EdgeDialogKey]::keybd_event(0x0D, 0, 2, [UIntPtr]::Zero)
} else {
    $lParam = [IntPtr](1 -bor ([EdgeDialogKey]::MapVirtualKey(0x0D, 0) -shl 16))
    [void][EdgeDialogKey]::PostMessage($proc.MainWindowHandle, 0x0100, [IntPtr]0x20, [IntPtr]0x39)
    [void][EdgeDialogKey]::PostMessage($proc.MainWindowHandle, 0x0101, [IntPtr]0x20, [IntPtr]0x39)
    Start-Sleep -Milliseconds 200
    [void][EdgeDialogKey]::PostMessage($proc.MainWindowHandle, 0x0100, [IntPtr]0x0D, $lParam)
    [void][EdgeDialogKey]::PostMessage($proc.MainWindowHandle, 0x0101, [IntPtr]0x0D, $lParam -bor [IntPtr](0xC0000000))
}
Start-Sleep -Milliseconds 800
$still = $root.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $winCond)
Write-Output (@{ confirmed = (-not $still); pid = $proc.Id; foreground_matched = ($fg -eq $proc.MainWindowHandle); picker_still_open = [bool]$still } | ConvertTo-Json -Compress)
if ($still) { exit 1 }
