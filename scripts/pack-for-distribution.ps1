# 诗词绘画系统 — 发布打包脚本
# 双击此文件运行，生成 poem-prompt-full.zip （含模型）

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot

function Write-Step($msg) { Write-Host ""; Write-Host "==> $msg" -ForegroundColor Cyan }
function Write-OK($msg)   { Write-Host "    [OK] $msg" -ForegroundColor Green }
function Write-Err($msg)  { Write-Host "    [ERR] $msg" -ForegroundColor Red }

Write-Host "============================================================" -ForegroundColor Magenta
Write-Host "   诗词绘画 — 发布打包"                                      -ForegroundColor Magenta
Write-Host "============================================================" -ForegroundColor Magenta

# ─── 配置 ─────────────────────────────────────────────
$sdWebUI  = "D:\sd-webui-forge"
$outZip   = "$projectRoot\..\poem-prompt-full.zip"

# 待打包的 3 个模型
$models = @(
    @{ Sub = "Stable-diffusion"; File = "GuoFeng3.4.safetensors" }
    @{ Sub = "ControlNet";       File = "control_v11p_sd15_scribble.pth" }
    @{ Sub = "Lora";             File = "MoXinV1.safetensors" }
)

# ─── 1. 验证模型存在 ──────────────────────────────────
Write-Step "1/4  验证 SD 模型可用"
foreach ($m in $models) {
    $p = "$sdWebUI\models\$($m.Sub)\$($m.File)"
    if (-not (Test-Path $p)) {
        Write-Err "缺失: $p"
        Read-Host "按回车退出"
        exit 1
    }
    $sizeMB = [math]::Round((Get-Item $p).Length / 1MB, 1)
    Write-OK "$($m.File) ($sizeMB MB)"
}

# ─── 2. 把模型暂时拷到 external_models/ ─────────────────
Write-Step "2/4  把模型整理到 external_models/"
$extDir = "$projectRoot\external_models"
if (Test-Path $extDir) { Remove-Item $extDir -Recurse -Force }
foreach ($m in $models) {
    $sub = "$extDir\$($m.Sub)"
    New-Item -ItemType Directory -Path $sub -Force | Out-Null
    Copy-Item "$sdWebUI\models\$($m.Sub)\$($m.File)" "$sub\$($m.File)"
    Write-OK "拷入 $($m.File)"
}

# ─── 3. 用 tar.exe 打包 ─────────────────────────────────
Write-Step "3/4  打包 zip (排除 node_modules / venv / 数据库 / .env 等)"
if (Test-Path $outZip) { Remove-Item $outZip -Force }

# 排除列表
$excludes = @(
    "--exclude=node_modules",
    "--exclude=.venv",
    "--exclude=__pycache__",
    "--exclude=*.pyc",
    "--exclude=.git",
    "--exclude=.env",
    "--exclude=*.db",
    "--exclude=*.sqlite3",
    "--exclude=backend/main.log",
    "--exclude=backend/uploads/artworks/*",
    "--exclude=dist",
    "--exclude=.superpowers",
    "--exclude=.claude/settings.local.json",
    "--exclude=tmp",
    "--exclude=promo/out/render*.log",
    "--exclude=promo/ref",
    "--exclude=external_models/.gitkeep"
)

Write-Host "    正在压缩，请等约 1-3 分钟（取决于硬盘速度）..."
$args = @("-a", "-cf", $outZip) + $excludes + @("-C", "$projectRoot\..", (Split-Path -Leaf $projectRoot))
& tar.exe @args

if (-not (Test-Path $outZip)) {
    Write-Err "tar 打包失败"
    Remove-Item $extDir -Recurse -Force -ErrorAction SilentlyContinue
    Read-Host "按回车退出"
    exit 1
}

$zipSizeGB = [math]::Round((Get-Item $outZip).Length / 1GB, 2)
Write-OK "包大小: $zipSizeGB GB"

# ─── 4. 清理 ────────────────────────────────────────────
Write-Step "4/4  清理临时文件"
Remove-Item $extDir -Recurse -Force
Write-OK "external_models/ 已清掉（避免污染日常开发）"

Write-Host ""
Write-Host "============================================================" -ForegroundColor Green
Write-Host "   ✓ 完成！"                                                  -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
Write-Host ""
Write-Host "  文件: $outZip"
Write-Host "  大小: $zipSizeGB GB"
Write-Host ""
Write-Host "  下一步: 上传到网盘（百度/阿里云盘/蓝奏云）发给对方"
Write-Host "  对方收到后双击 scripts\setup.ps1 一键安装"
Write-Host ""
Read-Host "按回车退出"
