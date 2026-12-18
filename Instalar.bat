@echo off
setlocal
cd /d "%~dp0"
echo Instalando SalvaSo...
set "PY="
where py >nul 2>&1 && set "PY=py -3"
if not defined PY (
    where python >nul 2>&1 && set "PY=python"
)
if not defined PY (
    echo Python 3 nao encontrado. Instale Python 3.10 ou superior em https://www.python.org/downloads/windows/
    pause
    exit /b 1
)
%PY% -m venv .venv
if errorlevel 1 goto erro
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto erro
echo Pronto. O SalvaSo sera aberto na bandeja do Windows.
start "" ".venv\Scripts\pythonw.exe" "%~dp0src\salvaso.pyw"
exit /b 0
:erro
echo A instalacao falhou. Consulte a mensagem acima.
pause
exit /b 1
