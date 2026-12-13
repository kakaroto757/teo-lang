@echo off
REM TeoCode para Windows — executavel unico (abre o TEO CODE completo).
REM Requer Python 3.10+ instalado (python.org, marcando "Add python.exe to PATH").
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
%PY% TeoCode.pyz %*
