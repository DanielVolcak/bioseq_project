@echo off
REM Paleisti Django serveri (Windows). Pirmiausia: setup.bat

set ROOT=%~dp0
set PROJECT=%ROOT%bioseq_project
set VENV=%PROJECT%\.venv

if not exist "%VENV%\Scripts\python.exe" (
    echo KLAIDA: Virtuali aplinka nerasta. Paleiskite setup.bat
    exit /b 1
)

echo === BioSeq Project — serveris ===
echo Adresas: http://127.0.0.1:8000/
echo.

"%VENV%\Scripts\python.exe" "%PROJECT%\manage.py" runserver
