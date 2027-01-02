' Hidden launcher for the Ruan-desk-stream-8842 task (T-BUFFY-0056).
' Task Scheduler runs wscript.exe on this file. desk-stream-task.cmd runs under cmd.exe with window style 0.
' The cmd file keeps the same environment and start line as before.
Option Explicit

Dim shell, fso, root, cmd, exitCode
Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
root = fso.GetParentFolderName(WScript.ScriptFullName)
cmd = """" & root & "\desk-stream-task.cmd"""
exitCode = shell.Run("cmd.exe /c " & cmd, 0, True)
WScript.Quit exitCode
