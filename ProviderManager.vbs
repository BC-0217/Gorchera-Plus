Option Explicit
Dim shell, folder, exe, entry
Set shell = CreateObject("WScript.Shell")
folder = Left(WScript.ScriptFullName, InStrRev(WScript.ScriptFullName, "\"))
exe = "pythonw.exe"
entry = folder & "manager.pyw"
shell.Run """" & exe & """ -I """ & entry & """", 0, False
