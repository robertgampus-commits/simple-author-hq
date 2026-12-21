@echo off
setlocal
cd /d "%~dp0"

where python >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    python "STUDIO\_build_studio.py"
    goto :eof
)

where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    py -3 "STUDIO\_build_studio.py"
    goto :eof
)

echo [HINWEIS] Python 3 wurde nicht gefunden. Das Autoren-HQ funktioniert als Markdown-System trotzdem normal.
pause
