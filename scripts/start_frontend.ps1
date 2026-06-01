$host.UI.RawUI.WindowTitle = "诗词绘画系统 - 前端服务 (端口5173)"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$projectRoot = Split-Path -Parent $scriptDir
Set-Location $projectRoot

Write-Host "==================================" -ForegroundColor Cyan
Write-Host " 诗词绘画系统 - 前端服务" -ForegroundColor Yellow
Write-Host " 监听: http://localhost:5173" -ForegroundColor Green
Write-Host "==================================" -ForegroundColor Cyan

function Start-FrontendServer {
    $proc = Start-Process -FilePath "npm" -ArgumentList "run", "dev" -PassThru -NoNewWindow -RedirectStandardOutput "$env:TEMP\poem_frontend_stdout.log" -RedirectStandardError "$env:TEMP\poem_frontend_stderr.log"
    return $proc
}

$frontendProc = Start-FrontendServer

Write-Host "[$(Get-Date -Format 'HH:mm:ss')] 前端进程已启动 (PID: $($frontendProc.Id))" -ForegroundColor DarkGray

$healthUrl = "http://localhost:5173"
$startTime = Get-Date

while ($true) {
    if ($frontendProc.HasExited) {
        $exitCode = $frontendProc.ExitCode
        Write-Host ""
        Write-Host "[$(Get-Date -Format 'HH:mm:ss')] 前端进程已退出 (退出码: $exitCode)" -ForegroundColor Red
        
        $runtime = (Get-Date) - $startTime
        if ($runtime.TotalSeconds -gt 10) {
            Write-Host "[$(Get-Date -Format 'HH:mm:ss')] 正在重启前端..." -ForegroundColor Yellow
            Start-Sleep -Seconds 2
            
            $frontendProc = Start-FrontendServer
            $startTime = Get-Date
            Write-Host "[$(Get-Date -Format 'HH:mm:ss')] 前端已重启 (PID: $($frontendProc.Id))" -ForegroundColor Green
        } else {
            Write-Host "[$(Get-Date -Format 'HH:mm:ss')] 前端启动后立即崩溃，等待10秒后重试..." -ForegroundColor Red
            Start-Sleep -Seconds 10
            $frontendProc = Start-FrontendServer
            $startTime = Get-Date
        }
    }
    
    try {
        $response = Invoke-WebRequest -Uri $healthUrl -UseBasicParsing -TimeoutSec 5
        if ((Get-Date) - $startTime -gt (New-TimeSpan -Seconds 5)) {
            Write-Host "[$(Get-Date -Format 'HH:mm:ss')] 前端正常 - PID: $($frontendProc.Id)" -ForegroundColor DarkGray
        }
    } catch {
        Write-Host "[$(Get-Date -Format 'HH:mm:ss')] 前端检查: $_" -ForegroundColor DarkYellow
    }
    
    Start-Sleep -Seconds 15
}