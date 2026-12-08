@echo off
cd /d "%~dp0"

where pyw >nul 2>nul
if %errorlevel%==0 (
    start "" pyw server.py
    exit /b
)

where pythonw >nul 2>nul
if %errorlevel%==0 (
    start "" pythonw server.py
    exit /b
)

where py >nul 2>nul
if %errorlevel%==0 (
    start "Modpack Vault" /min py server.py
    exit /b
)

where python >nul 2>nul
if %errorlevel%==0 (
    start "Modpack Vault" /min python server.py
    exit /b
)

echo Python не найден.
echo Установите Python 3 и включите пункт "Add Python to PATH".
pause
