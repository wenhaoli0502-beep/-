<#
.SYNOPSIS
  一键安装 Stable Diffusion WebUI Forge（免费本地 AI 绘图引擎）

.DESCRIPTION
  本脚本帮助你安装 SD WebUI Forge，这是一个更快、更省显存的 SD WebUI 版本。
  安装完成后，CDrawing 项目即可通过本地 API 使用免费的 AI 绘图服务：
  - 文本生成古风画作 (txt2img)
  - 手绘草图生成画作 (ControlNet Scribble)
  - 图片风格转换为古风 (img2img)

  硬件要求：NVIDIA 显卡 6GB+ 显存（推荐 8GB+）
  安装大小：约 10-20GB（含模型）

.NOTES
  首次安装大约需要 20-40 分钟（取决于网络速度）。
#>

param(
    [string]$InstallPath = "$env:USERPROFILE\sd-webui-forge",
    [switch]$SkipModelDownload,
    [switch]$StartAfterInstall
)

$ErrorActionPreference = "Stop"

# ═══════════════════════════════════════════════════════════
# 颜色输出
# ═══════════════════════════════════════════════════════════
function Write-Step { Write-Host "`n>>> $args" -ForegroundColor Cyan }
function Write-OK   { Write-Host "  ✓ $args" -ForegroundColor Green }
function Write-Warn { Write-Host "  ⚠ $args" -ForegroundColor Yellow }
function Write-Err  { Write-Host "  ✗ $args" -ForegroundColor Red }

# ═══════════════════════════════════════════════════════════
# 显示标题
# ═══════════════════════════════════════════════════════════
Clear-Host
Write-Host @"

  ╔══════════════════════════════════════════════════════════╗
  ║   Stable Diffusion WebUI Forge 一键安装脚本              ║
  ║   诗词绘画辅助系统 — 免费本地 AI 绘图引擎                ║
  ╚══════════════════════════════════════════════════════════╝

  安装路径: $InstallPath
  硬件要求: NVIDIA 显卡 6GB+ VRAM
  磁盘空间: 约 10-20GB

"@ -ForegroundColor Green

# ═══════════════════════════════════════════════════════════
# Step 1: 检查系统依赖
# ═══════════════════════════════════════════════════════════
Write-Step "Step 1/5: 检查系统依赖"

# Python
$python = $null
try {
    $pythonVersion = & python --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        $python = "python"
        Write-OK "Python: $pythonVersion"
    }
} catch {
    try {
        $pythonVersion = & python3 --version 2>&1
        if ($LASTEXITCODE -eq 0) {
            $python = "python3"
            Write-OK "Python: $pythonVersion"
        }
    } catch {}
}

if (-not $python) {
    Write-Err "Python 未安装或不在 PATH 中"
    Write-Host "  请从 https://www.python.org/downloads/ 下载 Python 3.10.x 或 3.11.x"
    Write-Host "  安装时务必勾选 'Add Python to PATH'"
    Write-Host ""
    $installPython = Read-Host "  是否现在打开 Python 下载页面？(y/n)"
    if ($installPython -eq 'y') { Start-Process "https://www.python.org/downloads/" }
    exit 1
}

# Git
try {
    $gitVersion = & git --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-OK "Git: $gitVersion"
    }
} catch {
    Write-Err "Git 未安装或不在 PATH 中"
    Write-Host "  请从 https://git-scm.com/download/win 下载 Git for Windows"
    Write-Host ""
    $installGit = Read-Host "  是否现在打开 Git 下载页面？(y/n)"
    if ($installGit -eq 'y') { Start-Process "https://git-scm.com/download/win" }
    exit 1
}

# GPU 检测
try {
    $gpuInfo = & nvidia-smi --query-gpu=name,memory.total --format=csv,noheader 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-OK "GPU: $gpuInfo"
    }
} catch {
    Write-Warn "未检测到 NVIDIA GPU 或 nvidia-smi 不可用"
    Write-Warn "SD WebUI 需要 NVIDIA GPU 才能正常运行"
    $continueWithout = Read-Host "  是否继续安装？(y/n)"
    if ($continueWithout -ne 'y') { exit 1 }
}

# ═══════════════════════════════════════════════════════════
# Step 2: 克隆 SD WebUI Forge
# ═══════════════════════════════════════════════════════════
Write-Step "Step 2/5: 下载 SD WebUI Forge"

if (Test-Path "$InstallPath\webui.py") {
    Write-OK "SD WebUI Forge 已存在于 $InstallPath"
    $reclone = Read-Host "  是否重新下载？(y/n)"
    if ($reclone -eq 'y') {
        Remove-Item -Recurse -Force $InstallPath -ErrorAction SilentlyContinue
    } else {
        Write-OK "跳过下载，使用现有安装"
    }
}

if (-not (Test-Path "$InstallPath\webui.py")) {
    Write-Host "  正在从 GitHub 克隆（约 2GB，请耐心等待）..."
    New-Item -ItemType Directory -Force $InstallPath | Out-Null
    git clone https://github.com/lllyasviel/stable-diffusion-webui-forge.git $InstallPath 2>&1 | ForEach-Object { Write-Host "    $_" }
    if ($LASTEXITCODE -ne 0) {
        Write-Err "克隆失败，请检查网络连接"
        Write-Host "  如果 GitHub 访问慢，可以尝试镜像:"
        Write-Host "  git clone https://ghproxy.com/https://github.com/lllyasviel/stable-diffusion-webui-forge.git $InstallPath"
        exit 1
    }
    Write-OK "SD WebUI Forge 下载完成"
}

# ═══════════════════════════════════════════════════════════
# Step 3: 首次启动（下载依赖并初始化）
# ═══════════════════════════════════════════════════════════
Write-Step "Step 3/5: 安装 Python 依赖（首次运行会下载约 5GB，请耐心等待）"

Push-Location $InstallPath
try {
    Write-Host "  正在启动 SD WebUI Forge 进行初始化..."
    Write-Host "  等待时间取决于网络速度，可能需要 10-30 分钟..."
    Write-Host ""
    Write-Warn "当看到 'Running on local URL: http://127.0.0.1:7860' 时，API 已就绪"
    Write-Warn "请等待该提示出现后，按 Ctrl+C 停止初始启动"
    Write-Host ""

    # 带 --api 首次启动来下载依赖
    & $python webui.py --api --no-half-vae --theme dark

} finally {
    Pop-Location
}

# ═══════════════════════════════════════════════════════════
# Step 4: 模型下载指引
# ═══════════════════════════════════════════════════════════
Write-Step "Step 4/5: 下载古风绘画模型"

Write-Host ""
Write-Host "  推荐模型（下载后放入 $InstallPath\models\Stable-diffusion\）:"
Write-Host ""

Write-Host "  ★ 国风模型（建议必装，1-2 个即可）：" -ForegroundColor Yellow
Write-Host "  1. 国风3 GuoFeng3 — 中华古典美学" -ForegroundColor Cyan
Write-Host "     下载: https://www.liblib.art/modelinfo/...  或  https://civitai.com/"
Write-Host "  2. 墨心 Moxin — 水墨风格优化" -ForegroundColor Cyan
Write-Host "     下载: https://civitai.com/models/176425/moxin"
Write-Host "  3. 2.5D 国风 — 介于写实与工笔之间" -ForegroundColor Cyan
Write-Host "     下载: https://www.liblib.art/"
Write-Host ""

Write-Host "  ☆ ControlNet 模型（草图生图必须）：" -ForegroundColor Yellow
Write-Host "  • control_v11p_sd15_scribble.pth (首次启动时会自动下载)" -ForegroundColor DarkGray
Write-Host ""

$modelDir = "$InstallPath\models\Stable-diffusion"
$cnModelDir = "$InstallPath\models\ControlNet"

Write-Host "  模型目录：" -ForegroundColor DarkGray
Write-Host "    主模型: $modelDir" -ForegroundColor DarkGray
Write-Host "    ControlNet: $cnModelDir" -ForegroundColor DarkGray
Write-Host ""

$openModelDir = Read-Host "  是否打开模型目录？(y/n)"
if ($openModelDir -eq 'y') { Start-Process $modelDir }

$openLiblib = Read-Host "  是否打开 LibLibAI（国内 AI 模型站）下载国风模型？(y/n)"
if ($openLiblib -eq 'y') { Start-Process "https://www.liblib.art/" }

$openCivitai = Read-Host "  是否打开 Civitai（国外 AI 模型站）搜索古风模型？(y/n)"
if ($openCivitai -eq 'y') { Start-Process "https://civitai.com/search/models?query=chinese+ink+painting" }

# ═══════════════════════════════════════════════════════════
# Step 5: 启动选项
# ═══════════════════════════════════════════════════════════
Write-Step "Step 5/5: 安装完成！"

Write-Host ""
Write-Host "  ╔══════════════════════════════════════════════════════════╗"
Write-Host "  ║            安装完成！启动命令如下：                      ║"
Write-Host "  ╠══════════════════════════════════════════════════════════╣"
Write-Host "  ║                                                        ║"
Write-Host "  ║  cd $InstallPath"
Write-Host "  ║  python webui.py --api                                  ║"
Write-Host "  ║                                                        ║"
Write-Host "  ║  --api 参数是必需的，它开启 API 供本项目调用             ║"
Write-Host "  ║                                                        ║"
Write-Host "  ╚══════════════════════════════════════════════════════════╝"
Write-Host ""

if ($StartAfterInstall) {
    Write-Host "  正在启动 SD WebUI Forge (带 --api)..." -ForegroundColor Cyan
    Start-Process -FilePath "powershell.exe" -ArgumentList "-NoExit", "-Command", "cd '$InstallPath'; python webui.py --api --no-half-vae"
}

Write-Host "  启动并放入模型后，你需要启动本项目的后端来使用:"
Write-Host "    cd D:\三创\02-人工智能基础\poem prompt\backend"
Write-Host "    python main.py"
Write-Host ""

$launchNow = Read-Host "  是否现在启动 SD WebUI Forge？(y/n)"
if ($launchNow -eq 'y') {
    Write-Host "  正在启动 SD WebUI Forge (带 --api)..."
    Start-Process -FilePath "powershell.exe" -ArgumentList "-NoExit", "-Command", "cd '$InstallPath'; python webui.py --api --no-half-vae --theme dark"
    Write-OK "SD WebUI Forge 已在新窗口启动"
    Write-Host ""
    Write-Host "  启动完成后（看到 http://127.0.0.1:7860），再运行本项目的后端:"
    Write-Host "    cd D:\三创\02-人工智能基础\poem prompt"
    Write-Host "    运行 scripts\launcher.ps1"
}

Write-Host ""
Write-Host "  ── 祝你创作愉快！── " -ForegroundColor Magenta
Write-Host ""
