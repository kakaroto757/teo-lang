@echo off
REM Instalador do Teo para Windows.
REM O nucleo nao tem dependencia obrigatoria: so confere se o Python existe.
REM Aceita o lancador "py" (padrao das builds novas) ou o "python" classico.
setlocal
cd /d "%~dp0"

set "PY="
py -3 --version >nul 2>&1 && set "PY=py -3"
if not defined PY (
    python --version >nul 2>&1 && set "PY=python"
)
if not defined PY (
    echo Python 3 nao encontrado. Instale do site python.org marcando
    echo "Add python.exe to PATH" e "tcl/tk and Tk".
    pause
    exit /b 1
)
echo Usando: %PY%

echo.
echo Teo pronto! Rode:
echo   %PY% teo.py exemplos\debug.teo
echo   %PY% teo_code.py
pause
