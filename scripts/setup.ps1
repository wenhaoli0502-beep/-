# 诗词绘画系统 — 一键安装脚本（给接手者用）
# 双击运行或在 PowerShell 中：powershell -ExecutionPolicy Bypass -File scripts\setup.ps1

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = "Stop"

# 切换到项目根目录
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot

function Write-Step($msg) {
    Write-Host ""
    Write-Host "==> $msg" -ForegroundColor Cyan
}

function Write-OK($msg)   { Write-Host "    [OK] $msg" -ForegroundColor Green }
function Write-Warn($msg) { Write-Host "    [WARN] $msg" -ForegroundColor Yellow }
function Write-Err($msg)  { Write-Host "    [ERR] $msg" -ForegroundColor Red }

Write-Host "============================================================" -ForegroundColor Magenta
Write-Host "   诗词绘画辅助系统 — 安装脚本"                              -ForegroundColor Magenta
Write-Host "============================================================" -ForegroundColor Magenta

# ─── 1. 检查前置工具 ───────────────────────────────────────
Write-Step "1/6  检查前置工具"

$tools = @{
    "node"   = "Node.js 18+ (https://nodejs.org/)"
    "npm"    = "npm (随 Node.js 一起装)"
    "python" = "Python 3.10+ (https://www.python.org/)"
}
$missing = @()
foreach ($t in $tools.Keys) {
    if (Get-Command $t -ErrorAction SilentlyContinue) {
        $v = & $t --version 2>$null | Select-Object -First 1
        Write-OK "$t : $v"
    } else {
        Write-Err "$t : 未安装 → 请装 $($tools[$t])"
        $missing += $t
    }
}
if ($missing.Count -gt 0) {
    Write-Host ""
    Write-Err "请先装完上面缺失的工具再跑这个脚本。"
    Read-Host "按回车退出"
    exit 1
}

# ─── 2. SD WebUI Forge 路径 ─────────────────────────────
Write-Step "2/6  定位 SD WebUI Forge"

$defaultSdPath = "D:\sd-webui-forge"
if (Test-Path "$defaultSdPath\webui.bat") {
    $sdPath = $defaultSdPath
    Write-OK "找到 SD WebUI: $sdPath"
} else {
    Write-Warn "默认路径 $defaultSdPath 没找到 SD WebUI"
    $sdPath = Read-Host "请输入 SD WebUI Forge 的安装路径（如 D:\sd-webui-forge）"
    if (-not (Test-Path "$sdPath\webui.bat")) {
        Write-Err "$sdPath 不是有效的 SD WebUI 目录。请先装 SD WebUI Forge。"
        Write-Host "下载地址：https://github.com/lllyasviel/stable-diffusion-webui-forge"
        Read-Host "按回车退出"
        exit 1
    }
}

# ─── 3. 装前端依赖 ──────────────────────────────────────
Write-Step "3/6  安装前端依赖 (npm install)"
try {
    npm install --no-audit --no-fund
    Write-OK "前端依赖装好"
} catch {
    Write-Err "npm install 失败：$_"
    Read-Host "按回车退出"
    exit 1
}

# ─── 4. 装后端 Python 依赖 ──────────────────────────────
# 用系统 python 安装 —— 与 一键启动.bat / start_backend.ps1 的 "python main.py" 一致，
# 避免"装进 .venv 但启动却用系统 python"导致启动时找不到依赖。
Write-Step "4/6  安装后端 Python 依赖（系统 Python）"

python -m pip install --upgrade pip -q
python -m pip install -r backend\requirements.txt
Write-OK "后端依赖装好"

# ─── 5. 拷模型到 SD WebUI ────────────────────────────────
Write-Step "5/6  把模型拷到 SD WebUI 对应目录"

if (-not (Test-Path "external_models")) {
    Write-Warn "项目里没有 external_models/ 目录，跳过模型拷贝"
    Write-Warn "需自行下载: GuoFeng3.4 + control_v11p_sd15_scribble + MoXinV1"
} else {
    $modelMap = @{
        "Stable-diffusion" = "$sdPath\models\Stable-diffusion"
        "ControlNet"       = "$sdPath\models\ControlNet"
        "Lora"             = "$sdPath\models\Lora"
    }
    foreach ($sub in $modelMap.Keys) {
        $src = "external_models\$sub"
        $dst = $modelMap[$sub]
        if (Test-Path $src) {
            if (-not (Test-Path $dst)) { New-Item -ItemType Directory -Path $dst -Force | Out-Null }
            Get-ChildItem $src -File | ForEach-Object {
                $dstFile = Join-Path $dst $_.Name
                if (Test-Path $dstFile) {
                    Write-OK "$($_.Name) 已存在，跳过"
                } else {
                    Copy-Item $_.FullName $dstFile
                    $sizeMB = [math]::Round($_.Length / 1MB, 1)
                    Write-OK "拷贝 $($_.Name) ($sizeMB MB) → $dst"
                }
            }
        }
    }
}

# ─── 6. 初始化配置 ──────────────────────────────────────
# 注意：后端读的是 backend\.env（main.py 在 backend 目录里 load_dotenv），
# 不是项目根的 .env —— 所以必须操作 backend\.env。
Write-Step "6/6  初始化后端配置 (backend\.env)"

if (-not (Test-Path "backend\.env")) {
    if (Test-Path "backend\.env.example") {
        Copy-Item "backend\.env.example" "backend\.env"
        Write-OK "backend\.env 已创建"
        Write-Host "        如需 AI 意境润色：编辑 backend\.env 填入 LLM_API_KEY" -ForegroundColor DarkGray
        Write-Host "        智谱 GLM-4-Flash 免费 key: https://open.bigmodel.cn" -ForegroundColor DarkGray
    }
} else {
    Write-OK "backend\.env 已存在，跳过"
}

# 数据库无需手动初始化：后端首次启动时（main.py startup 事件）自动建表并灌入种子数据
Write-OK "数据库将在首次启动后端时自动创建"

# ─── 完成 ──────────────────────────────────────────────
Write-Host ""
Write-Host "============================================================" -ForegroundColor Green
Write-Host "   ✓ 安装完成！下一步："                                       -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
Write-Host ""
Write-Host "  1. 双击项目根目录的 [一键启动.bat]"
Write-Host "  2. 等 SD WebUI 加载完成（首次约 3 分钟）"
Write-Host "  3. 浏览器访问 http://127.0.0.1:5173"
Write-Host ""
Read-Host "按回车退出"
