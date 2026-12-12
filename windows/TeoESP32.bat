@echo off
REM TeoESP32 para Windows — ESP32 virtual (servidor /cmd) num executavel so.
REM Requer Python 3.10+ instalado (python.org, marcando "Add python.exe to PATH").
REM Uso: TeoESP32.bat [--porta=8080]
setlocal
cd /d "%~dp0"
set "PY="
py -3 --version >nul 2>&1 && set "PY=py -3"
if not defined PY python --version >nul 2>&1 && set "PY=python"
if not defined PY (
    echo Python 3 nao encontrado. Instale de https://www.python.org/downloads/
    echo marcando "Add python.exe to PATH" e "tcl/tk and Tk".
    pause
    exit /b 1
)
%PY% TeoESP32.pyz %*
