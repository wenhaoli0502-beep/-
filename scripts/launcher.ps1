$host.UI.RawUI.WindowTitle = "诗词绘画系统 - 服务状态面板"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$projectRoot = Split-Path -Parent $scriptDir
$backendScript = Join-Path $scriptDir "start_backend.ps1"
$frontendScript = Join-Path $scriptDir "start_frontend.ps1"

Clear-Host

function Write-Banner {
    Write-Host ""
    Write-Host "  ╔══════════════════════════════════════════════╗" -ForegroundColor Cyan
    Write-Host "  ║       诗词绘画辅助系统 - 服务状态面板        ║" -ForegroundColor Yellow
    Write-Host "  ╚══════════════════════════════════════════════╝" -ForegroundColor Cyan
    Write-Host ""
}

function Test-Service {
    param([string]$Url, [string]$Name)
    try {
        $r = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 3
        return @{ Name=$Name; Url=$Url; Status="RUNNING"; Color="Green"; Detail="HTTP $($r.StatusCode)" }
    } catch {
        return @{ Name=$Name; Url=$Url; Status="STOPPED"; Color="Red"; Detail="无法连接" }
    }
}

# 关闭可能残留的旧进程
Write-Host "正在清理旧进程..." -ForegroundColor DarkGray
Get-Process -Name "python" -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -like "*poem*" -or $_.CommandLine -like "*main.py*" } | Stop-Process -Force -ErrorAction SilentlyContinue
Get-Process -Name "node" -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -like "*vite*" } | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2

# 启动后端守护进程
Write-Host "正在启动后端服务守护进程..." -ForegroundColor Yellow
$backendWindow = Start-Process -FilePath "powershell.exe" -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-File", "`"$backendScript`"" -PassThru

# 启动前端守护进程
Write-Host "正在启动前端服务守护进程..." -ForegroundColor Yellow
$frontendWindow = Start-Process -FilePath "powershell.exe" -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-File", "`"$frontendScript`"" -PassThru

# 等待服务启动
Write-Host "等待服务启动..." -ForegroundColor DarkGray
Start-Sleep -Seconds 8

# 状态监控循环
$running = $true
$iteration = 0

while ($running) {
    $iteration++
    
    $backendStatus = Test-Service -Url "http://localhost:8000/health" -Name "后端 API"
    $frontendStatus = Test-Service -Url "http://localhost:5173" -Name "前端应用"
    $sdWebuiStatus = Test-Service -Url "http://127.0.0.1:7860" -Name "SD WebUI (绘图)"

    Clear-Host
    Write-Banner

    Write-Host "  更新时间: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')  (第 $iteration 次检查)" -ForegroundColor DarkGray
    Write-Host ""
    Write-Host "  ┌──────────────────┬──────────┬──────────────────────────┐" -ForegroundColor DarkGray
    Write-Host "  │ 服务名称         │ 状态     │ 地址                     │" -ForegroundColor DarkGray
    Write-Host "  ├──────────────────┼──────────┼──────────────────────────┤" -ForegroundColor DarkGray

    $bColor = if ($backendStatus.Status -eq "RUNNING") { "Green" } else { "Red" }
    $fColor = if ($frontendStatus.Status -eq "RUNNING") { "Green" } else { "Red" }
    $sColor = if ($sdWebuiStatus.Status -eq "RUNNING") { "Green" } else { "Yellow" }

    Write-Host ("  │ {0,-16} │ " -f $backendStatus.Name) -NoNewline
    Write-Host ($backendStatus.Status.PadRight(8)) -ForegroundColor $bColor -NoNewline
    Write-Host (" │ {0,-24} │" -f $backendStatus.Url)

    Write-Host ("  │ {0,-16} │ " -f $frontendStatus.Name) -NoNewline
    Write-Host ($frontendStatus.Status.PadRight(8)) -ForegroundColor $fColor -NoNewline
    Write-Host (" │ {0,-24} │" -f $frontendStatus.Url)

    Write-Host ("  │ {0,-16} │ " -f $sdWebuiStatus.Name) -NoNewline
    Write-Host ($sdWebuiStatus.Status.PadRight(8)) -ForegroundColor $sColor -NoNewline
    Write-Host (" │ {0,-24} │" -f $sdWebuiStatus.Url)

    Write-Host "  └──────────────────┴──────────┴──────────────────────────┘" -ForegroundColor DarkGray
    
    Write-Host ""
    
    if ($backendStatus.Status -eq "RUNNING" -and $frontendStatus.Status -eq "RUNNING") {
        Write-Host "  ✓ 核心服务运行正常！" -ForegroundColor Green
        if ($sdWebuiStatus.Status -ne "RUNNING") {
            Write-Host "  ⚠ SD WebUI 未运行，绘图功能不可用" -ForegroundColor Yellow
            Write-Host "    启动命令: cd $env:USERPROFILE\sd-webui-forge; python webui.py --api" -ForegroundColor DarkGray
        } else {
            Write-Host "  ✓ SD WebUI 就绪，绘图功能可用" -ForegroundColor Green
        }
        Write-Host "  浏览器访问: " -NoNewline
        Write-Host "http://localhost:5173" -ForegroundColor Cyan
        
        # 首次全部就绪后自动打开浏览器
        if ($iteration -eq 1) {
            Start-Process "http://localhost:5173"
        }
    } else {
        Write-Host "  ✗ 部分服务异常，守护进程将自动重启" -ForegroundColor Red
        if ($backendStatus.Status -ne "RUNNING") {
            Write-Host "    后端异常: $($backendStatus.Detail)" -ForegroundColor Red
        }
        if ($frontendStatus.Status -ne "RUNNING") {
            Write-Host "    前端异常: $($frontendStatus.Detail)" -ForegroundColor Red
        }
    }
    if ($sdWebuiStatus.Status -ne "RUNNING") {
        Write-Host ""
        Write-Host "  💡 提示: SD WebUI 是免费的本地绘图引擎" -ForegroundColor DarkGray
        Write-Host "     运行 scripts/install_sd_webui.ps1 一键安装" -ForegroundColor DarkGray
    }
    
    Write-Host ""
    Write-Host "  按 Ctrl+C 停止所有服务" -ForegroundColor DarkGray
    Write-Host "  守护进程窗口保持打开即可，关闭则停止监控" -ForegroundColor DarkGray
    
    Start-Sleep -Seconds 10
}