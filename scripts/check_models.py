# -*- coding: utf-8 -*-
"""模型自检 —— 启动服务后运行，确认 4 个 AI 组件是否都真正生效。

用法（在项目根目录，先双击过 一键启动.bat 让服务跑起来）：
    python scripts\check_models.py

它会逐项检查并给出问题的解决办法，专治"模型装了却没生效"。
"""
import sys
import os

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

try:
    import requests
except ImportError:
    print("缺少 requests，请先：python -m pip install -r backend\\requirements.txt")
    sys.exit(1)

SD = os.getenv("SD_WEBUI_URL", "http://127.0.0.1:7860").rstrip("/")
ENV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "backend", ".env")

print("=" * 58)
print("  诗词绘画系统 —— 模型自检")
print("=" * 58)

all_ok = True

# 0. SD 是否在运行
try:
    requests.get(f"{SD}/sdapi/v1/progress", timeout=5).raise_for_status()
except Exception:
    print(f"[X] SD WebUI 没在运行（{SD}）")
    print("    请先双击 一键启动.bat，等 SD 窗口出现 'Running on local URL' 再来跑本检查。")
    sys.exit(1)

# 1. 主模型
try:
    model = requests.get(f"{SD}/sdapi/v1/options", timeout=5).json().get("sd_model_checkpoint", "")
except Exception:
    model = ""
if any(k in model.lower() for k in ("guofeng", "moxin")) or "国风" in model:
    print(f"[OK] (1) 主模型     : {model}")
else:
    all_ok = False
    print(f"[!!] (1) 主模型     : {model or '未知'}  <- 不是古风模型！")
    print("         去 http://127.0.0.1:7860 左上角下拉框切换到 GuoFeng3.4，否则画风不对。")

# 2. ControlNet scribble
try:
    cn = [m for m in requests.get(f"{SD}/controlnet/model_list", timeout=5).json().get("model_list", [])
          if m and "scribble" in m.lower()]
except Exception:
    cn = []
if cn:
    print(f"[OK] (2) ControlNet : {cn[0]}")
else:
    all_ok = False
    print("[!!] (2) ControlNet : 缺失！  <- 画板模式会降级、手绘草图不生效。")
    print("         把 control_v11p_sd15_scribble.pth(约1.4GB) 拷到 SD 的 models\\ControlNet\\")

# 3. 墨心 LoRA
try:
    loras = [l["name"] for l in requests.get(f"{SD}/sdapi/v1/loras", timeout=5).json()]
except Exception:
    loras = []
if any("moxin" in l.lower() for l in loras):
    print("[OK] (3) 墨心 LoRA  : MoXinV1")
else:
    all_ok = False
    print("[!!] (3) 墨心 LoRA  : 缺失！  <- 水墨笔触会变弱（SD 找不到会静默忽略，不报错，最隐蔽）。")
    print("         把 MoXinV1.safetensors 拷到 SD 的 models\\Lora\\")

# 4. LLM 润色（可选）
key = ""
if os.path.exists(ENV):
    for ln in open(ENV, encoding="utf-8", errors="ignore"):
        if ln.strip().startswith("LLM_API_KEY="):
            key = ln.split("=", 1)[1].strip()
            break
if key:
    print("[OK] (4) AI 润色    : 已配置 key（中文诗句智能润色生效）")
else:
    print("[--] (4) AI 润色    : 未配置（用本地词表，功能正常，翻译略生硬）")
    print("         可选：在 backend\\.env 填 LLM_API_KEY（智谱 GLM-4-Flash 免费）")

print("-" * 58)
if all_ok:
    print("结论：核心模型(1)(2)(3)全部就绪，可以正常生图。")
else:
    print("结论：有组件未生效，按上面 [!!] 的提示处理后重新检查。")
print("=" * 58)
