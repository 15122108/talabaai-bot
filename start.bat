@echo off
chcp 65001 >nul
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" goto run

echo Virtual muhit yaratilmoqda...
set "PYEXE="
where py >nul 2>nul && set "PYEXE=py -3"
if not defined PYEXE (
    where python >nul 2>nul && set "PYEXE=python"
)
if not defined PYEXE (
    for %%V in (313 312 311) do (
        if exist "%LOCALAPPDATA%\Programs\Python\Python%%V\python.exe" (
            set "PYEXE=%LOCALAPPDATA%\Programs\Python\Python%%V\python.exe"
        )
    )
)
if not defined PYEXE (
    echo.
    echo Python topilmadi. Avval Python 3.11+ o'rnating:
    echo     winget install -e --id Python.Python.3.12
    echo So'ng bu faylni qayta ishga tushiring.
    pause
    exit /b 1
)

%PYEXE% -m venv .venv
if errorlevel 1 (
    echo Virtual muhit yaratilmadi.
    pause
    exit /b 1
)

echo Kutubxonalar o'rnatilmoqda... Bu bir necha daqiqa olishi mumkin.
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo Kutubxonalar o'rnatilmadi. Internet aloqasini tekshiring.
    pause
    exit /b 1
)

:run
echo.
echo TalabaAI ishga tushmoqda (auto-restart rejimi)...
echo To'xtatish uchun Ctrl+C bosing.
echo.
call run_forever.bat
