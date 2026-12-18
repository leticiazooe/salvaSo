@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" (
    call Instalar.bat
    exit /b
)
start "" ".venv\Scripts\pythonw.exe" "%~dp0src\salvaso.pyw"
