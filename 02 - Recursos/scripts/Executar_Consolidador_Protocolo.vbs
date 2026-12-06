Set shell = CreateObject("WScript.Shell")
Set rx = New RegExp
rx.Pattern = "run_id=([A-Za-z0-9_-]{3,64})"
rx.IgnoreCase = True

runId = ""
If WScript.Arguments.Count > 0 Then
    Set matches = rx.Execute(WScript.Arguments(0))
    If matches.Count > 0 Then
        runId = matches(0).SubMatches(0)
    End If
End If

cmd = "python ""E:\Agentes IA Monavi\02 - Recursos\scripts\consolidar_planilhas.py"""
If runId <> "" Then
    cmd = cmd & " --run-id " & runId
End If

shell.Run cmd, 0, False
