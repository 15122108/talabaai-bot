@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo TalabaAI har doim qayta ishga tushadi. To'xtatish uchun Ctrl+C bosing.
echo.

:loop
".venv\Scripts\python.exe" bot.py
echo.
echo Bot to'xtadi. 5 soniyadan keyin qayta ishga tushadi...
timeout /t 5 /nobreak >nul 2>nul || ping -n 6 127.0.0.1 >nul
goto loop
