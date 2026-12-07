@echo off
setlocal
cd /d "%~dp0"
title EthnoGen Nexus v2.1 Launcher

set "PYTHON_EXE=%~dp0.venv\Scripts\python.exe"
if not exist "%PYTHON_EXE%" (
    echo [ERROR] Python virtual environment not found at:
    echo         "%PYTHON_EXE%"
    echo Please verify the .venv directory exists before launching.
    pause
    exit /b 1
)

if not exist "%~dp0bin\vina.exe" (
    echo [WARN] AutoDock Vina binary not found at "%~dp0bin\vina.exe".
)

if "%~1"=="1" goto :MODE_DASHBOARD
if "%~1"=="2" goto :MODE_SCREEN
if "%~1"=="3" goto :MODE_OVERNIGHT

echo ============================================================================
echo   ETHNOGEN NEXUS v2.1 -- ONE-CLICK PROJECT LAUNCHER
echo ============================================================================
echo   Workspace : %~dp0
echo   Python    : %PYTHON_EXE%
echo.
echo   Select launch mode (auto-starts [1] in 3 seconds):
echo     [1] Backend + Frontend Web Dashboard (http://127.0.0.1:8000) [DEFAULT]
echo     [2] Dashboard + Quick 2-Seed Production Screen (6LU7.pdb)
echo     [3] Dashboard + Full Overnight Multi-Target Screen
echo ============================================================================
echo.

powershell -NoProfile -Command "if ([Console]::IsInputRedirected) { exit 1 }; $end=(Get-Date).AddSeconds(3); while ((Get-Date) -lt $end) { if ([Console]::KeyAvailable) { $k=[Console]::ReadKey($true).KeyChar; if ($k -eq '2') { exit 2 }; if ($k -eq '3') { exit 3 }; if ($k -eq '1') { exit 1 } }; Start-Sleep -Milliseconds 100 }; exit 1"
set "MODE=%errorlevel%"

if "%MODE%"=="2" goto :MODE_SCREEN
if "%MODE%"=="3" goto :MODE_OVERNIGHT

:MODE_DASHBOARD
echo.
echo [LAUNCH] Starting EthnoGen Unified Backend + Frontend Server on port 8000...
echo          Dashboard URLs:
echo            Main         : http://127.0.0.1:8000/
echo            Dev          : http://127.0.0.1:8000/dev
echo            CGPT         : http://127.0.0.1:8000/CGPT
echo            Claude       : http://127.0.0.1:8000/Claude
echo            Minimal      : http://127.0.0.1:8000/minimal
echo            Phytochemical: http://127.0.0.1:8000/phytochemical
echo            API Docs     : http://127.0.0.1:8000/docs
echo.
echo          Press Ctrl+C in this window to stop the server.
echo.
start "" /min cmd /c "ping -n 4 127.0.0.1 >nul && start http://127.0.0.1:8000"
"%PYTHON_EXE%" api_unified.py
set "EXIT_CODE=%errorlevel%"
goto :END

:MODE_SCREEN
echo.
echo [LAUNCH] Starting Backend + Frontend Server in a separate window...
start "EthnoGen Web Server (Port 8000)" /D "%~dp0" cmd /k call "%PYTHON_EXE%" api_unified.py
start "" /min cmd /c "ping -n 4 127.0.0.1 >nul && start http://127.0.0.1:8000"
echo [LAUNCH] Running 2-seed Ayurvedic screen against 6LU7.pdb...
echo.
"%PYTHON_EXE%" run_production_screen.py --library ayur --target 6LU7.pdb --n-seeds 2 --n-per-seed 5
set "EXIT_CODE=%errorlevel%"
goto :END

:MODE_OVERNIGHT
echo.
echo [LAUNCH] Starting Backend + Frontend Server in a separate window...
start "EthnoGen Web Server (Port 8000)" /D "%~dp0" cmd /k call "%PYTHON_EXE%" api_unified.py
start "" /min cmd /c "ping -n 4 127.0.0.1 >nul && start http://127.0.0.1:8000"
echo [LAUNCH] Running Overnight Multi-Target Production Screen...
echo.
"%PYTHON_EXE%" run_overnight_production.py
set "EXIT_CODE=%errorlevel%"
goto :END

:END
echo.
if not "%EXIT_CODE%"=="0" (
    echo [EXIT] EthnoGen exited with error code %EXIT_CODE%.
) else (
    echo [EXIT] EthnoGen finished cleanly.
)
pause
exit /b %EXIT_CODE%
