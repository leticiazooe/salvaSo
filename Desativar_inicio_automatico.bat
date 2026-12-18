@echo off
reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Run" /v SalvaSo /f >nul 2>&1
echo Inicializacao automatica removida. Feche o SalvaSo pela bandeja.
pause
