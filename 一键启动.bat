@echo off
chcp 65001 >nul
title 诗词绘画系统 - 一键启动
cd /d "%~dp0"

echo.
echo ============================================================
echo            诗词绘画辅助系统 - 一键启动
echo ============================================================
echo.

REM ── 1. SD WebUI（绕过 bat 链，直接用 venv python 启动 launch.py）──
curl -s -o nul --max-time 2 http://127.0.0.1:7860/ 2>nul
if %ERRORLEVEL%==0 (
    echo [SD WebUI]   已运行  http://127.0.0.1:7860
) else (
    if exist "D:\sd-webui-forge\venv\Scripts\python.exe" (
        echo [SD WebUI]   启动中... 默认加载 GuoFeng3.4 国风模型
        start "SD WebUI - 古风绘画引擎" /D "D:\sd-webui-forge" cmd /k "venv\Scripts\python.exe launch.py --api --theme dark"
    ) else (
        echo [SD WebUI]   未安装，请检查 D:\sd-webui-forge\venv
    )
)

REM ── 2. 后端 ──
curl -s -o nul --max-time 2 http://127.0.0.1:8000/api/ai/config 2>nul
if %ERRORLEVEL%==0 (
    echo [后端 API]   已运行  http://127.0.0.1:8000
) else (
    echo [后端 API]   启动中...
    start "诗词绘画 - 后端" /D "%~dp0backend" cmd /k "python main.py"
)

REM ── 3. 前端 ──
curl -s -o nul --max-time 2 http://127.0.0.1:5173/ 2>nul
if %ERRORLEVEL%==0 (
    echo [前端 App]   已运行  http://127.0.0.1:5173
) else (
    echo [前端 App]   启动中...
    start "诗词绘画 - 前端" /D "%~dp0" cmd /k "npm run dev"
)

echo.
echo ============================================================
echo  启动命令已下达
echo  - 前端:     http://127.0.0.1:5173
echo  - 后端:     http://127.0.0.1:8000
echo  - SD WebUI: http://127.0.0.1:7860 (首启需 1-2 分钟)
echo ============================================================
echo.
echo 等待 60 秒后自动打开浏览器（SD WebUI 后台继续加载）...
timeout /t 60 /nobreak >nul
start http://127.0.0.1:5173
exit
