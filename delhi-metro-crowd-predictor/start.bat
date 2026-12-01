@echo off
setlocal
title Delhi Metro Crowd Predictor

REM ---- Move to the script's own folder ----
cd /d "%~dp0"

REM ---- Sanity checks ----
if not exist "app.py" (
    echo [ERROR] app.py not found in %CD%
    echo         Place this .bat file in the project root.
    pause
    exit /b 1
)

if not exist "delhi_metro_crowd_model.pkl" (
    echo [ERROR] delhi_metro_crowd_model.pkl not found.
    echo         Run:  python train_model.py
    pause
    exit /b 1
)

REM ---- Check Python ----
where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python not found on PATH.
    echo         Install Python or add it to PATH.
    pause
    exit /b 1
)

REM ---- Kill any existing process on port 5000 (optional but avoids "port in use") ----
for /f "tokens=5" %%p in ('netstat -ano ^| findstr ":5000" ^| findstr LISTENING') do (
    echo [INFO] Port 5000 already in use by PID %%p - terminating...
    taskkill /PID %%p /F >nul 2>nul
)

REM ---- Start the Flask API in a new window ----
echo [1/2] Starting Flask API on http://127.0.0.1:5000 ...
start "Delhi Metro API" cmd /k "python app.py"

REM ---- Wait for the server to come up ----
echo [2/2] Waiting for API to be ready...
set "READY="
for /l %%i in (1,1,20) do (
    timeout /t 1 /nobreak >nul
    powershell -NoProfile -Command "try { (Invoke-WebRequest -UseBasicParsing -Uri http://127.0.0.1:5000/options -TimeoutSec 1).StatusCode } catch { exit 1 }" >nul 2>nul
    if not errorlevel 1 (
        set "READY=1"
        goto :open
    )
)

:open
if defined READY (
    echo [OK] API is up. Opening browser...
    start "" "http://127.0.0.1:5000"
) else (
    echo [WARN] API did not respond within 20s. Opening browser anyway...
    echo        Check the "Delhi Metro API" window for errors.
    start "" "http://127.0.0.1:5000"
)

REM ---- Keep this launcher window open briefly so user sees the message ----
timeout /t 3 /nobreak >nul
exit /b 0