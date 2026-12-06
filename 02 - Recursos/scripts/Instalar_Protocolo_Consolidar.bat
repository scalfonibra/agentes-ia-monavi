@echo off
chcp 65001 >nul
set "VBS_PATH=E:\Agentes IA Monavi\02 - Recursos\scripts\Executar_Consolidador_Protocolo.vbs"
set "REG_KEY=HKCU\Software\Classes\monaviconsolidar"

reg add "%REG_KEY%" /ve /d "URL:Monavi Consolidador Protocol" /f >nul
reg add "%REG_KEY%" /v "URL Protocol" /d "" /f >nul
reg add "%REG_KEY%\shell\open\command" /ve /d "wscript.exe \"%VBS_PATH%\" \"%%1\"" /f >nul

echo Protocolo monaviconsolidar:// registrado com sucesso!
