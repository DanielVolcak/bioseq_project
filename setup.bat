@echo off
REM =============================================================================
REM BioSeq Project — vienkartinis paruošimas (Windows)
REM =============================================================================
REM Naudojimas:
REM   cd first-assigment
REM   setup.bat
REM   run.bat
REM =============================================================================

set ROOT=%~dp0
set PROJECT=%ROOT%bioseq_project
set VENV=%PROJECT%\.venv

echo === BioSeq Project — setup ===
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo KLAIDA: python nerastas. Idiekite Python 3.10+ is python.org
    exit /b 1
)

if not exist "%VENV%\Scripts\python.exe" (
    echo Kuriamas virtuali aplinka...
    python -m venv "%VENV%"
) else (
    echo Virtuali aplinka jau egzistuoja.
)

echo Idiegiamos priklausomybes...
"%VENV%\Scripts\python.exe" -m pip install --upgrade pip -q
"%VENV%\Scripts\pip.exe" install -r "%PROJECT%\requirements.txt" -q

echo Paleidziamos migracijos...
"%VENV%\Scripts\python.exe" "%PROJECT%\manage.py" migrate --noinput

echo Django patikra...
"%VENV%\Scripts\python.exe" "%PROJECT%\manage.py" check

echo.
echo === Setup baigtas sekmingai ===
echo Paleisti serveri: run.bat
echo Naršykleje: http://127.0.0.1:8000/
echo.
