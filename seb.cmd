@echo off
rem Atalho do seb-normas para Windows: roda o seb sem ativar o ambiente Python.
rem Funciona no PowerShell e no Prompt de Comando, mesmo com a execucao de scripts bloqueada.
rem Uso (na pasta do projeto):  .\seb buscar "dia critico"     ou     seb web --abrir   (no cmd)
setlocal
set "RAIZ=%~dp0"
if not exist "%RAIZ%.venv\Scripts\seb.exe" (
    echo O ambiente do seb ainda nao foi instalado nesta pasta. Rode:
    echo     python -m venv .venv
    echo     .venv\Scripts\python.exe -m pip install -e .
    exit /b 1
)
set "PYTHONIOENCODING=utf-8"
"%RAIZ%.venv\Scripts\seb.exe" %*
exit /b %ERRORLEVEL%
