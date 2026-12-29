' Hidden launcher for the Buffy outbox drain task.
' Task Scheduler runs wscript.exe on this file. The cmd file runs with window style 0.
Option Explicit

Dim shell, fso, root, cmd, exitCode
Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
root = fso.GetParentFolderName(WScript.ScriptFullName)
cmd = """" & root & "\run-outbox-drain.cmd"""
exitCode = shell.Run(cmd, 0, True)
WScript.Quit exitCode
