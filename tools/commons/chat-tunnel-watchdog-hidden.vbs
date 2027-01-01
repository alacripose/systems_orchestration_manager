Option Explicit
Dim shell, fso, scriptDir, root, watchdogScript, nodeExe, cmd
Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
scriptDir = fso.GetParentFolderName(WScript.ScriptFullName)
root = fso.GetParentFolderName(fso.GetParentFolderName(fso.GetParentFolderName(scriptDir)))
watchdogScript = scriptDir & "\chat-tunnel-watchdog.mjs"
nodeExe = "C:\Users\ala\AppData\Local\hermes\node\node.exe"
If Not fso.FileExists(nodeExe) Then nodeExe = "node.exe"
If Not fso.FileExists(watchdogScript) Then WScript.Quit 1
cmd = """" & nodeExe & """ """ & watchdogScript & """"
shell.Run cmd, 0, False
