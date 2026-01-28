@echo off
REM Start mtga-tracker-daemon on Windows
REM This must run on Windows side, not in WSL

echo Checking if MTG Arena is running...
tasklist /FI "IMAGENAME eq MTGA.exe" 2>NUL | find /I /N "MTGA.exe">NUL
if "%ERRORLEVEL%"=="1" (
    echo [ERROR] MTG Arena is not running!
    echo Please start MTG Arena first, then run this script again.
    pause
    exit /b 1
)

echo MTG Arena detected!
echo.
echo Starting mtga-tracker-daemon...
echo The daemon will run in this window.
echo Keep this window open while using the tool.
echo.
echo API will be available at: http://localhost:6842
echo.

REM Get the directory where this batch file is located
set SCRIPT_DIR=%~dp0

REM Start the daemon (this will block and show output)
"%SCRIPT_DIR%bin\mtga-tracker-daemon.exe"

pause
