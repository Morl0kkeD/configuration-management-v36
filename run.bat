@echo off
setlocal
set PYTHONUTF8=1
if exist "%~dp0.venv\Scripts\python.exe" (
    "%~dp0.venv\Scripts\python.exe" -m src.main %*
) else (
    python -m src.main %*
)
exit /b %errorlevel%
