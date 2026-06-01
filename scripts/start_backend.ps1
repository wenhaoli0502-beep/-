$host.UI.RawUI.WindowTitle = "诗词绘画系统 - 后端服务 (端口8000)"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$projectRoot = Split-Path -Parent $scriptDir
$backendDir = Join-Path $projectRoot "backend"

Set-Location $backendDir

Write-Host "==================================" -ForegroundColor Cyan
Write-Host " 诗词绘画系统 - 后端服务" -ForegroundColor Yellow
Write-Host " 监听: http://localhost:8000" -ForegroundColor Green
Write-Host "==================================" -ForegroundColor Cyan

function Start-BackendServer {
    $proc = Start-Process -FilePath "python" -ArgumentList "main.py" -PassThru -NoNewWindow -RedirectStandardOutput "$env:TEMP\poem_backend_stdout.log" -RedirectStandardError "$env:TEMP\poem_backend_stderr.log"
    return $proc
}

$backendProc = Start-BackendServer

Write-Host "[$(Get-Date -Format 'HH:mm:ss')] 后端进程已启动 (PID: $($backendProc.Id))" -ForegroundColor DarkGray

$healthUrl = "http://localhost:8000/health"
$startTime = Get-Date

while ($true) {
    if ($backendProc.HasExited) {
        $exitCode = $backendProc.ExitCode
        Write-Host ""
        Write-Host "[$(Get-Date -Format 'HH:mm:ss')] 后端进程已退出 (退出码: $exitCode)" -ForegroundColor Red
        
        $runtime = (Get-Date) - $startTime
        if ($runtime.TotalSeconds -gt 10) {
            Write-Host "[$(Get-Date -Format 'HH:mm:ss')] 正在重启后端..." -ForegroundColor Yellow
            Start-Sleep -Seconds 2
            
            $backendProc = Start-BackendServer
            $startTime = Get-Date
            Write-Host "[$(Get-Date -Format 'HH:mm:ss')] 后端已重启 (PID: $($backendProc.Id))" -ForegroundColor Green
        } else {
            Write-Host "[$(Get-Date -Format 'HH:mm:ss')] 后端启动后立即崩溃，等待10秒后重试..." -ForegroundColor Red
            Start-Sleep -Seconds 10
            $backendProc = Start-BackendServer
            $startTime = Get-Date
        }
    }
    
    try {
        $response = Invoke-WebRequest -Uri $healthUrl -UseBasicParsing -TimeoutSec 5
        if ($response.StatusCode -eq 200 -and ((Get-Date) - $startTime).TotalSeconds -gt 5) {
            Write-Host "[$(Get-Date -Format 'HH:mm:ss')] 后端正常 - PID: $($backendProc.Id)" -ForegroundColor DarkGray
        }
    } catch {
        Write-Host "[$(Get-Date -Format 'HH:mm:ss')] 健康检查失败: $_" -ForegroundColor DarkYellow
    }
    
    Start-Sleep -Seconds 15
}