' Hidden launcher for the wick-chat-tunnel-refresh task.
' Task Scheduler runs wscript.exe on this file. node runs with window style 0, so no window shows on Ala's desktop.
Option Explicit

Dim shell, nodeExe, script, cmd
Set shell = CreateObject("WScript.Shell")
nodeExe = "C:\Users\ala\AppData\Local\hermes\node\node.exe"
script = "F:\Documents\systems_orchestration_manager\lives\wick\store-watch\chat-tunnel-refresh.mjs"
cmd = """" & nodeExe & """ """ & script & """"
shell.Run cmd, 0, True
