@echo off
title Poem Painting - Launcher
cd /d "%~dp0"

echo ============================================================
echo            Poem Painting Assistant - Launcher
echo ============================================================
echo.

REM --- 1. SD WebUI ---
curl -s -o nul --max-time 2 http://127.0.0.1:7860/ 2>nul
if %ERRORLEVEL%==0 (
    echo [SD WebUI]  already running   http://127.0.0.1:7860
) else (
    if exist "D:\sd-webui-forge\venv\Scripts\python.exe" (
        echo [SD WebUI]  starting...  loads GuoFeng3.4 model
        start "SD WebUI" /D "D:\sd-webui-forge" cmd /k "venv\Scripts\python.exe launch.py --api --theme dark"
    ) else (
        echo [SD WebUI]  NOT FOUND at D:\sd-webui-forge\venv
    )
)

REM --- 2. Backend ---
curl -s -o nul --max-time 2 http://127.0.0.1:8000/api/ai/config 2>nul
if %ERRORLEVEL%==0 (
    echo [Backend]   already running   http://127.0.0.1:8000
) else (
    echo [Backend]   starting...
    start "Poem Backend" /D "%~dp0backend" cmd /k "python main.py"
)

REM --- 3. Frontend ---
curl -s -o nul --max-time 2 http://127.0.0.1:5173/ 2>nul
if %ERRORLEVEL%==0 (
    echo [Frontend]  already running   http://127.0.0.1:5173
) else (
    echo [Frontend]  starting...
    start "Poem Frontend" /D "%~dp0" cmd /k "npm run dev"
)

echo.
echo ============================================================
echo  Launch commands sent.
echo  - Frontend:  http://127.0.0.1:5173
echo  - Backend:   http://127.0.0.1:8000
echo  - SD WebUI:  http://127.0.0.1:7860  (first start ~1-2 min)
echo ============================================================
echo.
echo Opening browser in 60s (SD keeps loading in background)...
timeout /t 60 /nobreak >nul
start http://127.0.0.1:5173
exit
