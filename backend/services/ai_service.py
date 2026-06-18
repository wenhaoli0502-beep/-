"""
AI Image Generation Service — Stable Diffusion WebUI

Primary provider: local Stable Diffusion WebUI (free, no API costs)
  - txt2img: text to ancient Chinese style painting
  - img2img + ControlNet Scribble: sketch to ancient Chinese style painting
  - img2img: uploaded image style transfer to ancient Chinese style

Usage:
  1. Install SD WebUI Forge (recommended) or AUTOMATIC1111
  2. Launch with --api flag: webui.bat --api
  3. Set SD_WEBUI_URL in .env (default: http://127.0.0.1:7860)
  4. Load a good Chinese/ancient-style checkpoint + ControlNet scribble model
"""

import asyncio
import base64
import hashlib
import io
import json
import os
import random
import time
from collections import OrderedDict
from typing import Optional, Dict, Any

import requests
from PIL import Image

from services.poem_translator import contains_chinese, translate_imagery
from services.prompt_polish import polish_poem_to_imagery


# 检测古风模型用的关键字（统一来源，避免三处重复）
CHINESE_MODEL_KEYWORDS = (
    "guofeng", "国风", "moxin", "墨心", "shuimo", "水墨",
    "chinese", "gufeng", "古风", "2.5d", "ancient",
)


def _matches_chinese_model(name: str) -> bool:
    name_lower = (name or "").lower()
    return any(kw in name_lower for kw in CHINESE_MODEL_KEYWORDS)


# 各风格的 SD 提示词（统一来源，/presets 端点直接复用）
STYLE_PROMPTS = {
    "ink": {
        "name": "水墨风",
        # 水墨画法锚定。只描述"画法/介质/构图"，不塞具体景物（山/水/雾），
        # 也不强制色调——内容和颜色完全交给用户 prompt；prompt 没提色时
        # "natural soft colors" 让事物以本色呈现。
        # （无 prompt 时由 SCENES 随机注入场景，不受此处影响。）
        # MoXin LoRA 0.5 + 官方触发词 shuimobysim——0.3 时笔触感被 GuoFeng
        # 盖住（用户反馈"没有水墨风格"），0.55 开始带出册页装裱/题字伪影，
        # 0.5 是水墨味与干净画面的平衡点。
        "positive": (
            "<lora:MoXinV1:0.5>, shuimobysim, "
            "(traditional Chinese ink wash painting:1.4), (水墨画:1.3), "
            "expressive ink brushstrokes, soft ink wash gradients, "
            "light watercolor wash, natural soft colors, "
            "generous white space, minimalist composition, subtle ink outline, "
            "delicate brushwork, serene poetic atmosphere, "
            "elegant traditional Chinese aesthetic"
        ),
        # 强力排除写实摄影 — GuoFeng3 在缺少 prompt 时会滑回真实风
        "negative": (
            "(photograph:1.5), (photo:1.4), (DSLR:1.4), (realistic photo:1.4), "
            "(photorealistic:1.4), (3D render:1.3), (CGI:1.3), "
            "oil painting, thick paint, heavy paint texture, "
            "neon colors, oversaturated, cartoon, anime, "
            "(monochrome:1.2), (pure black and white:1.2), "
            "abstract splatter, random ink blobs, distorted, "
            "still life arrangement, tableware, plate, dish, food plating, "
            "(calligraphy inscription:1.4), (chinese characters text:1.4), "
            "(seal stamp:1.4), (red seal:1.4), (red stamp:1.3), "
            "scroll mounting, picture frame, furniture, "
            "page fold, book pages, album leaf border, paper seam, "
            "busy composition, modern building, technology, urban skyline"
        ),
    },
    "classical": {
        "name": "古典长卷",
        # 工笔重彩画法锚定：石青石绿+朱砂泥金矿物色、细线勾勒、绢本质感。
        # 只锚画种不锚景物（"青绿山水/landscape"会硬塞山水内容，已去除），
        # 画什么由用户 prompt 决定。
        # 失去 landscape 锚后模型容易滑向 3D 卡通渲染（实测空山诗变游戏场景），
        # 用 (2D painting)+绢本质感正锚 + (3D/video game:1.5) 重权负锚双向压制。
        "positive": (
            "(工笔重彩:1.4), (traditional Chinese gongbi painting:1.4), "
            "(2D flat traditional painting:1.3), painted on silk scroll, "
            "antique silk texture, fine ink linework, "
            "mineral pigment colors, malachite green and azurite blue, "
            "vermilion and gold accents, meticulous decorative detail, "
            "elegant classical Chinese painting masterpiece"
        ),
        "negative": (
            "(photograph:1.5), (photo:1.4), (realistic photo:1.4), (photorealistic:1.4), "
            "(DSLR:1.4), (3D render:1.5), (CGI:1.5), (video game graphics:1.5), "
            "(cartoon:1.5), (anime:1.4), (grayscale photo:1.3), "
            "(indoor:1.3), (palace interior:1.3), desaturated, loose rough sketch, "
            "western oil painting"
        ),
    },
    "modern": {
        "name": "现代拼贴",
        # 现代国风平面插画：扁平色块、装饰构成。重权强调 flat illustration 反写实。
        # 只锚画法不锚景物（原 "stylized mountains clouds" 会硬塞山云，已去除）。
        "positive": (
            "(contemporary Chinese illustration:1.4), (flat illustration:1.4), "
            "(modern guofeng graphic art:1.3), clean flat color shapes, "
            "elegant limited palette, decorative minimalist composition, "
            "poster design, clean crisp edges"
        ),
        "negative": (
            "(photograph:1.5), (photo:1.4), (photorealistic:1.5), (realistic:1.4), "
            "(DSLR:1.4), (3D render:1.4), (CGI:1.3), "
            "texture noise, grunge, messy detail, oil painting, grayscale photo"
        ),
    },
    "abstract": {
        "name": "氛围抽象",
        # 写意泼墨抽象：留白、晕染、意到笔不到。MoXin LoRA 加笔触，重权反写实。
        "positive": (
            "<lora:MoXinV1:0.4>, (abstract ink wash painting:1.5), (xieyi freehand ink:1.4), "
            "(flowing ink washes:1.3), atmospheric minimal composition, generous white space, "
            "soft ink gradients, suggestive abstract forms, dreamlike poetic zen mood, "
            "traditional Chinese ink"
        ),
        "negative": (
            "(photograph:1.5), (photo:1.4), (photorealistic:1.5), (realistic:1.4), "
            "(DSLR:1.4), (3D render:1.4), (CGI:1.3), "
            "sharp literal detail, busy composition, rigid geometry, oil painting, cartoon, anime"
        ),
    },
}


class AIImageService:
    def __init__(self):
        # ── SD WebUI 配置 ──
        self.sd_webui_url = os.getenv("SD_WEBUI_URL", "http://127.0.0.1:7860").rstrip("/")
        self.sd_webui_timeout = int(os.getenv("SD_WEBUI_TIMEOUT", "120"))

        # 原生分辨率上限（超过此值才启用 hires fix）
        # GuoFeng3.4 等 SD1.5 微调模型在 1024x1024 直出质量已经很好，无需 hires fix
        self.sd_native_resolution = int(os.getenv("SD_NATIVE_RESOLUTION", "1024"))
        self.enable_hires_fix = os.getenv("SD_ENABLE_HIRES_FIX", "true").lower() == "true"

        # ── 模型路径（用户可在 SD WebUI 中安装后配置）──
        self.controlnet_scribble_model = os.getenv(
            "CONTROLNET_SCRIBBLE_MODEL",
            "control_v11p_sd15_scribble [d4ba5898]"
        )
        self.controlnet_module = os.getenv("CONTROLNET_MODULE", "scribble_hed")

        # ── 缓存（真 LRU，存 base64 图片体积大，限制 5 条）──
        # 命中场景：同一 prompt+草图+参数极短时间内重复提交（防抖兜底）
        self.cache: "OrderedDict[str, dict]" = OrderedDict()
        self.cache_size = int(os.getenv("SD_CACHE_SIZE", "5"))

        # ── 速率限制 ──
        self.rate_limit: dict[str, dict] = {}
        self.max_requests_per_minute = 30
        self.max_requests_per_hour = 300
        self._last_rate_limit_sweep: float = 0.0

        # ── 运行时检测 ──
        self._sd_available: bool | None = None
        self._sd_current_model: str = ""          # 当前加载的模型名称
        self._sd_models: list[str] = []
        self._sd_samplers: list[str] = []
        self._sd_controlnet_available: bool | None = None
        self._last_health_check: float = 0

        # ── 模型列表（前端展示用）──
        # 仅暴露两种用户可达的模式：
        #   - 文生图 (txt2img)             — 对话模式 / 创作室空草图
        #   - ControlNet 草图生图          — 创作室手绘草图
        # 上传图片→img2img 路径已下线，相关模型条目也一并移除。
        self.models = {
            "sd_webui": {
                "sd-txt2img": {
                    "name": "SD 文生图",
                    "description": "Stable Diffusion 文生图。推荐搭配「国风3」或「墨心」模型。",
                    "quality_levels": ["standard", "high"],
                    "default_quality": "high",
                    "max_size": "2048x2048",
                    "type": "text-to-image",
                },
                "sd-controlnet-scribble": {
                    "name": "ControlNet 草图生图",
                    "description": "手绘草图精准转古风画作，基于 ControlNet Scribble。推荐搭配「墨心」模型。",
                    "quality_levels": ["standard"],
                    "default_quality": "standard",
                    "max_size": "1024x1024",
                    "type": "sketch-to-image",
                },
            }
        }

    # ═══════════════════════════════════════════════════════════════
    # 主入口
    # ═══════════════════════════════════════════════════════════════

    async def generate_ancient_style_image(
        self,
        sketch_image: Optional[str],
        prompt: str,
        style: str = "ink",
        negative_prompt: Optional[str] = None,
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """生成古风图片。

        Args:
            sketch_image: base64 编码的草图/上传图片（可选）
            prompt: 用户文本提示词
            style: 风格标识 (ink / classical / modern / abstract)
            negative_prompt: 负向提示词（可选）
            params: 额外参数（resolution, steps, cfg, denoising, work_mode, quality）

        Returns:
            {"success": True/False, "image": "base64...", "provider": "sd_webui", ...}
        """
        # ── 缓存检查（OrderedDict.move_to_end 实现真 LRU）──
        cache_key = self._cache_key(sketch_image or "", prompt, style, params)
        if cache_key in self.cache:
            print(f"[SD] Cache hit: {cache_key[:16]}...")
            self.cache.move_to_end(cache_key)
            result = dict(self.cache[cache_key])
            result["cached"] = True
            return result

        # ── 服务可用性检查 ──
        sd_ready = await self._ensure_sd_webui_available()
        if not sd_ready:
            return {
                "success": False,
                "error": (
                    "Stable Diffusion WebUI 未运行。请启动 SD WebUI 后再试。\n"
                    f"预期地址: {self.sd_webui_url}\n"
                    "启动命令: webui.bat --api   或   webui.sh --api\n"
                    "首次使用请运行: scripts/install_sd_webui.ps1"
                ),
                "params": params or {},
            }

        # ── 构建提示词 ──
        # _compose_prompt 内可能调用 LLM 润色（阻塞 HTTP），放线程池避免卡事件循环
        prompt_data = await asyncio.to_thread(
            self._compose_prompt, sketch_image, prompt, style, negative_prompt
        )
        full_prompt = prompt_data["positive"]
        full_negative = prompt_data["negative"]

        # ── 解析参数 ──
        params = params or {}
        work_mode = params.get("work_mode", "text")
        steps = int(params.get("steps", 30))
        cfg = float(params.get("cfg", 7.5))
        denoising = float(params.get("denoising", 0.75))
        quality = params.get("quality", "high")
        resolution = self._parse_resolution(params.get("resolution", "1024x1024"))

        # 高质量模式 → 更多步数
        if quality == "high":
            steps = max(steps, 30)

        has_image = bool(sketch_image and len(sketch_image) > 100)

        try:
            # ── 模式 1: 草图生图 → ControlNet Scribble（ControlNet 不可用时降级为 img2img）──
            if has_image and work_mode == "drawing":
                fallback_warning = None
                if self._sd_controlnet_available:
                    try:
                        result = await self._sd_controlnet_generate(
                            sketch_image, full_prompt, full_negative,
                            style, steps, cfg, resolution
                        )
                        self._store_in_cache(cache_key, result)
                        return result
                    except Exception as cn_err:
                        print(f"[SD] ControlNet failed ({cn_err}), falling back to img2img")
                        fallback_warning = f"ControlNet 调用失败 ({cn_err})，已切换为 img2img 模式"
                else:
                    fallback_warning = "ControlNet 未安装，已使用 img2img 模式（草图控制较弱）"
                # ControlNet 不可用或失败 → img2img 降级（低降噪保留草图构图）
                result = await self._sd_img2img_generate(
                    sketch_image, full_prompt, full_negative,
                    style, steps, cfg, 0.55, resolution
                )
                result["warning"] = fallback_warning
                self._store_in_cache(cache_key, result)
                return result

            # ── 模式 2: 纯文本 → txt2img ──
            else:
                result = await self._sd_txt2img_generate(
                    full_prompt, full_negative, style, steps, cfg, resolution
                )
                self._store_in_cache(cache_key, result)
                return result

        except requests.exceptions.ConnectionError:
            self._sd_available = False
            return {
                "success": False,
                "error": f"无法连接 SD WebUI ({self.sd_webui_url})，请确认服务已启动",
                "params": params,
            }
        except requests.exceptions.Timeout:
            return {
                "success": False,
                "error": f"SD WebUI 响应超时 ({self.sd_webui_timeout}s)，请尝试降低分辨率或步数",
                "params": params,
            }
        except Exception as e:
            print(f"[SD] Generation error: {e}")
            return {
                "success": False,
                "error": f"生成失败: {str(e)}",
                "params": params,
            }

    # ═══════════════════════════════════════════════════════════════
    # SD WebUI — txt2img（文生图）
    # ═══════════════════════════════════════════════════════════════

    async def _sd_txt2img_generate(
        self, prompt: str, negative_prompt: str, style: str,
        steps: int, cfg: float, resolution: tuple[int, int]
    ) -> Dict[str, Any]:
        """调用 SD WebUI txt2img API，高分辨率自动启用 hires fix。"""
        width, height = resolution
        max_native = max(width, height)
        use_hires = self.enable_hires_fix and max_native > self.sd_native_resolution

        payload = {
            "prompt": prompt,
            "negative_prompt": negative_prompt,
            "steps": steps,
            "cfg_scale": cfg,
            "width": width,
            "height": height,
            "sampler_name": "DPM++ 2M Karras",
            "batch_size": 1,
            "n_iter": 1,
            "seed": -1,
            # GuoFeng3 官方推荐 Clip skip 2（动漫系底模通用）：
            # 默认 1 会让构图怪异并加重仕女倾向
            "override_settings": {"CLIP_stop_at_last_layers": 2},
        }

        if use_hires:
            # 计算放大倍数使得至少一边接近原始分辨率
            upscale = max_native / self.sd_native_resolution
            payload["enable_hr"] = True
            payload["hr_scale"] = round(upscale, 1)
            payload["hr_upscaler"] = "R-ESRGAN 4x+ Anime6B"
            payload["hr_second_pass_steps"] = max(10, steps // 3)
            payload["denoising_strength"] = 0.45
            # SD WebUI Forge 必需的额外字段，缺失会引发
            # TypeError: argument of type 'NoneType' is not iterable
            payload["hr_sampler_name"] = "DPM++ 2M Karras"
            payload["hr_prompt"] = ""
            payload["hr_negative_prompt"] = ""
            print(f"[SD] txt2img hires fix: {width}x{height}, upscale={upscale:.1f}x")

        print(f"[SD] txt2img: {width}x{height}, steps={steps}, cfg={cfg}")
        response = await self._sd_api_post("/sdapi/v1/txt2img", payload)
        return self._parse_sd_response(response, "txt2img")

    # ═══════════════════════════════════════════════════════════════
    # SD WebUI — img2img（图生图 / 风格迁移）
    # ═══════════════════════════════════════════════════════════════

    async def _sd_img2img_generate(
        self, image_data: str, prompt: str, negative_prompt: str,
        style: str, steps: int, cfg: float, denoising: float,
        resolution: tuple[int, int]
    ) -> Dict[str, Any]:
        """调用 SD WebUI img2img API 进行风格迁移。"""
        init_b64 = self._clean_base64(image_data)

        # 预处理：统一尺寸以提高质量
        init_b64 = self._resize_base64_image(init_b64, max_size=1024)

        # 按上传图的实际比例调整输出尺寸（避免拉伸变形）
        width, height = self._fit_resolution_to_image(init_b64, resolution)

        payload = {
            "init_images": [init_b64],
            "prompt": prompt,
            "negative_prompt": negative_prompt,
            "steps": steps,
            "cfg_scale": cfg,
            "width": width,
            "height": height,
            "denoising_strength": denoising,
            "sampler_name": "DPM++ 2M Karras",
            "batch_size": 1,
            "n_iter": 1,
            "seed": -1,
            "resize_mode": 2,  # Resize and fill：保留比例不拉伸
            "override_settings": {"CLIP_stop_at_last_layers": 2},
        }

        print(f"[SD] img2img: {width}x{height}, denoising={denoising}")
        response = await self._sd_api_post("/sdapi/v1/img2img", payload)
        return self._parse_sd_response(response, "img2img")

    # ═══════════════════════════════════════════════════════════════
    # SD WebUI — ControlNet Scribble（草图生图）
    # ═══════════════════════════════════════════════════════════════

    async def _sd_controlnet_generate(
        self, sketch_data: str, prompt: str, negative_prompt: str,
        style: str, steps: int, cfg: float, resolution: tuple[int, int]
    ) -> Dict[str, Any]:
        """调用 SD WebUI txt2img + ControlNet Scribble 进行草图生图。

        使用 txt2img 端点（而非 img2img）：ControlNet 仅通过草图引导结构，
        文字提示词完全控制画面风格与内容，避免草图颜色/色调"渗入"结果。
        """
        sketch_b64 = self._clean_base64(sketch_data)

        # 预处理草图：增强线条，去除背景噪点（会反相成黑底白线，ControlNet 专用）
        sketch_b64 = self._preprocess_sketch_for_controlnet(sketch_b64)

        width, height = resolution

        # ControlNet 配置 — weight 0.6 让草图引导构图、主体稳定落位，模型自由上色
        # 实测（2026-06-09，真模型到位后 A/B）：
        #   0.85+ → 潦草草图被原样描线、背景发黑，得不到水墨彩；
        #   0.45~0.65 → 主体落位 + 水彩 + 留白宣纸（甜点区），0.6 主体最稳；
        #   <0.3 → 草图基本被忽略。
        cn_weight = float(os.getenv("CONTROLNET_WEIGHT", "0.6"))
        cn_guidance_end = float(os.getenv("CONTROLNET_GUIDANCE_END", "0.80"))

        # resize_mode 用字符串而非整数 1 —— 独立的 sd-webui-controlnet 扩展
        # （秋叶整合包等）的 ControlNetUnit 对该字段校验更严，传整数会 pydantic
        # 校验失败报 500；字符串 "Crop and Resize" 两种 ControlNet 实现都接受。
        controlnet_args = [{
            "input_image": sketch_b64,
            "module": self.controlnet_module,
            "model": self.controlnet_scribble_model,
            "weight": cn_weight,
            "guidance_start": 0.0,
            "guidance_end": cn_guidance_end,
            "resize_mode": "Crop and Resize",
            "pixel_perfect": True,
        }]

        # 使用 txt2img 端点：草图只通过 ControlNet 影响结构，不作为 init_image
        payload = {
            "prompt": prompt,
            "negative_prompt": negative_prompt,
            "steps": steps,
            "cfg_scale": cfg,
            "width": width,
            "height": height,
            "sampler_name": "DPM++ 2M Karras",
            "batch_size": 1,
            "n_iter": 1,
            "seed": -1,
            "override_settings": {"CLIP_stop_at_last_layers": 2},
            "alwayson_scripts": {
                "controlnet": {"args": controlnet_args}
            },
        }

        # 高分辨率启用 hires fix
        max_native = max(width, height)
        if self.enable_hires_fix and max_native > self.sd_native_resolution:
            upscale = max_native / self.sd_native_resolution
            payload["enable_hr"] = True
            payload["hr_scale"] = round(upscale, 1)
            payload["hr_upscaler"] = "R-ESRGAN 4x+ Anime6B"
            payload["hr_second_pass_steps"] = max(8, steps // 4)
            payload["denoising_strength"] = 0.45
            payload["hr_sampler_name"] = "DPM++ 2M Karras"
            payload["hr_prompt"] = ""
            payload["hr_negative_prompt"] = ""

        print(f"[SD] ControlNet scribble (txt2img): {width}x{height}, weight={cn_weight}")
        response = await self._sd_api_post("/sdapi/v1/txt2img", payload)

        result = self._parse_sd_response(response, "controlnet-scribble")
        result["params"] = result.get("params", {})
        result["params"]["controlnet_model"] = self.controlnet_scribble_model
        return result

    # ═══════════════════════════════════════════════════════════════
    # SD WebUI — 健康检查 & 能力探测
    # ═══════════════════════════════════════════════════════════════

    async def _ensure_sd_webui_available(self) -> bool:
        """确保 SD WebUI 可用（带缓存，每 30 秒最多检测一次）。"""
        now = time.time()
        if self._sd_available is not None and (now - self._last_health_check) < 30:
            return self._sd_available

        try:
            # 检查 /sdapi/v1/samplers 作为健康探针
            resp = await asyncio.to_thread(
                requests.get,
                f"{self.sd_webui_url}/sdapi/v1/samplers",
                timeout=10,
            )
            if resp.status_code == 200:
                self._sd_available = True
                self._sd_samplers = [s["name"] for s in resp.json()]
                self._last_health_check = now
                # 探测当前加载的模型
                await self._detect_model()
                # 探测 ControlNet 是否可用
                await self._check_controlnet()
                print(f"[SD] WebUI available: model={self._sd_current_model}, samplers={len(self._sd_samplers)}")
                return True
        except Exception as e:
            print(f"[SD] Health check failed: {e}")

        self._sd_available = False
        self._last_health_check = now
        return False

    async def _detect_model(self):
        """探测 SD WebUI 当前加载的模型名称。"""
        try:
            # /sdapi/v1/options 返回当前配置，包含正在使用的模型名
            resp = await asyncio.to_thread(
                requests.get,
                f"{self.sd_webui_url}/sdapi/v1/options",
                timeout=10,
            )
            if resp.status_code == 200:
                data = resp.json()
                model_title = data.get("sd_model_checkpoint", "")
                self._sd_current_model = model_title
                if model_title:
                    if _matches_chinese_model(model_title):
                        print(f"[SD] [OK] 古风模型已加载: {model_title}")
                    else:
                        print(f"[SD] [WARN] 未检测到古风专用模型，当前: {model_title}")
                        print(f"[SD] [WARN] 建议: 安装国风3 (GuoFeng3) 或 墨心 (Moxin)")
        except Exception as e:
            print(f"[SD] Model detection failed: {e}")

    async def _check_controlnet(self):
        """检测 ControlNet 扩展是否已安装，并自动选择最佳 scribble 模型。

        关键修复：过滤掉 None/空字符串。Forge 内置 ControlNet UI 即便没装任何模型，
        /controlnet/model_list 也会返回 [None]，长度为 1 但实际不可用。

        不缓存结果：跟随健康检查（30s TTL）每轮重测。否则后端比 SD 先启动时，
        首次探测失败会把 False 永久缓存，SD 就绪后画板模式仍被锁死在 img2img 降级。
        """
        try:
            resp = await asyncio.to_thread(
                requests.get,
                f"{self.sd_webui_url}/controlnet/model_list",
                timeout=10,
            )
            if resp.status_code == 200:
                raw_models = resp.json().get("model_list", [])
                # 过滤掉 None / 空串 / "None" 字符串 — 这些是 Forge 的占位
                valid_models = [
                    m for m in raw_models
                    if m and isinstance(m, str) and m.lower() not in ("none", "")
                ]
                self._sd_controlnet_available = len(valid_models) > 0
                print(
                    f"[SD] ControlNet: {'available' if self._sd_controlnet_available else 'no usable models'} "
                    f"(raw={len(raw_models)}, valid={len(valid_models)})"
                )
                if self._sd_controlnet_available:
                    # 自动匹配最佳 scribble 模型（忽略版本哈希）
                    configured = self.controlnet_scribble_model.lower().split(" [")[0]
                    chosen = None
                    for m in valid_models:
                        if configured in m.lower() or "scribble" in m.lower():
                            chosen = m
                            break
                    # 没匹配到 scribble，但有其它模型 — 仍然不能用 scribble 路径
                    if chosen:
                        self.controlnet_scribble_model = chosen
                        print(f"[SD] ControlNet scribble model: {chosen}")
                    else:
                        # 有 ControlNet 模型但没有 scribble 类的 → 关掉草图模式
                        print(
                            f"[SD] No scribble-type ControlNet model among {valid_models}, "
                            "drawing mode will fall back to img2img"
                        )
                        self._sd_controlnet_available = False
                return
        except Exception as e:
            print(f"[SD] ControlNet check failed: {e}")
        self._sd_controlnet_available = False

    async def get_progress(self) -> Dict[str, Any]:
        """代理 SD WebUI /sdapi/v1/progress 端点供前端轮询。

        返回 {"progress": 0..1, "eta_seconds": float, "active": bool} 等字段。
        SD 未运行时返回 active=False，避免前端轮询循环报错。
        """
        if self._sd_available is False:
            return {"active": False, "progress": 0.0, "eta_seconds": 0.0}
        try:
            resp = await asyncio.to_thread(
                requests.get,
                f"{self.sd_webui_url}/sdapi/v1/progress",
                params={"skip_current_image": "true"},
                timeout=5,
            )
            if resp.status_code != 200:
                return {"active": False, "progress": 0.0, "eta_seconds": 0.0}
            data = resp.json()
            return {
                "active": bool(data.get("state", {}).get("job", "")) or data.get("progress", 0) > 0,
                "progress": float(data.get("progress", 0.0) or 0.0),
                "eta_seconds": float(data.get("eta_relative", 0.0) or 0.0),
                "current_step": int(data.get("state", {}).get("sampling_step", 0) or 0),
                "total_steps": int(data.get("state", {}).get("sampling_steps", 0) or 0),
            }
        except Exception:
            return {"active": False, "progress": 0.0, "eta_seconds": 0.0}

    # ═══════════════════════════════════════════════════════════════
    # 公共查询方法
    # ═══════════════════════════════════════════════════════════════

    @property
    def service_providers(self) -> list:
        """返回服务提供商列表（当前只有 sd_webui，无论是否就绪都返回，前端可据此引导启动）。"""
        return ["sd_webui"]

    def get_service_status(self) -> Dict[str, Any]:
        """返回服务状态（供前端 /api/ai/config 调用）。"""
        if self._sd_available:
            model_info = self._sd_current_model or "未知模型"
            if _matches_chinese_model(self._sd_current_model or ""):
                reason = f"古风模型已就绪: {model_info}"
            else:
                reason = f"SD WebUI 运行中 ({self.sd_webui_url})，当前模型: {model_info}。⚠️ 建议安装国风3/墨心模型以获得最佳古风效果。"
            return {
                "available": True,
                "reason": reason,
                "current_model": self._sd_current_model,
            }
        else:
            return {
                "available": False,
                "reason": (
                    f"SD WebUI 未运行 ({self.sd_webui_url})。"
                    "请启动 SD WebUI (webui.bat --api)"
                ),
            }

    def get_available_models(self) -> Dict[str, Any]:
        """返回可用模型列表（供前端展示）。"""
        return self.models

    def check_rate_limit(self, ip_address: str) -> bool:
        """检查 IP 速率限制。"""
        now = time.time()
        if ip_address not in self.rate_limit:
            self.rate_limit[ip_address] = {"requests": [], "last_cleanup": now}

        self._cleanup_rate_limit(ip_address, now)

        minute_requests = [
            t for t in self.rate_limit[ip_address]["requests"]
            if now - t < 60
        ]
        if len(minute_requests) >= self.max_requests_per_minute:
            print(f"[SD] Rate limit: {ip_address} exceeded minute limit")
            return False

        hour_requests = [
            t for t in self.rate_limit[ip_address]["requests"]
            if now - t < 3600
        ]
        if len(hour_requests) >= self.max_requests_per_hour:
            print(f"[SD] Rate limit: {ip_address} exceeded hour limit")
            return False

        self.rate_limit[ip_address]["requests"].append(now)
        return True

    # ═══════════════════════════════════════════════════════════════
    # 内部辅助
    # ═══════════════════════════════════════════════════════════════

    async def _sd_api_post(self, endpoint: str, payload: dict) -> dict:
        """向 SD WebUI API 发送 POST 请求。"""
        url = f"{self.sd_webui_url}{endpoint}"
        response = await asyncio.to_thread(
            requests.post,
            url,
            json=payload,
            timeout=self.sd_webui_timeout,
        )
        response.raise_for_status()
        return response.json()

    def _parse_sd_response(self, response: dict, mode: str) -> Dict[str, Any]:
        """解析 SD WebUI 的标准响应（包含 base64 图片）。"""
        images = response.get("images", [])
        if not images:
            raise RuntimeError("SD WebUI 未返回图片")

        # SD WebUI 返回的图片已经是 base64 编码
        image_b64 = images[0]

        # 提取 seed（SD WebUI 在 info 字段中返回 JSON 字符串）
        seed = None
        info_raw = response.get("info", "")
        try:
            info = json.loads(info_raw)
            if isinstance(info, dict):
                seed = info.get("seed")
        except (json.JSONDecodeError, TypeError):
            # info 可能是纯文本或其他格式，忽略解析错误
            print(f"[SD] Could not parse seed from info field: {repr(info_raw[:100])}")

        result: Dict[str, Any] = {
            "success": True,
            "images": images,
            "image": image_b64,
            "provider": "sd_webui",
            "model": f"sd-{mode}",
            "seed": seed,
            "params": {
                "mode": mode,
                "model": f"sd-{mode}",
                "seed": seed,
            },
        }

        # 在顶层也暴露 seed 方便前端展示
        if seed is not None:
            result["seed"] = seed

        return result

    def _cache_key(self, sketch: str, prompt: str, style: str,
                   params: Optional[Dict[str, Any]]) -> str:
        # 草图哈希用 sha1 全量（避免前 100 字节都是 PNG header 导致碰撞）
        # params 用 sorted JSON 保证 key 稳定
        sketch_hash = hashlib.sha1(sketch.encode()).hexdigest() if sketch else ""
        params_str = json.dumps(params or {}, sort_keys=True, default=str)
        raw = f"{sketch_hash}|{prompt}|{style}|{params_str}"
        return hashlib.sha1(raw.encode()).hexdigest()

    def _store_in_cache(self, cache_key: str, result: Dict[str, Any]):
        while len(self.cache) >= self.cache_size:
            self.cache.popitem(last=False)  # 弹出最旧
        self.cache[cache_key] = result

    def _cleanup_rate_limit(self, ip: str, now: float):
        self.rate_limit[ip]["requests"] = [
            t for t in self.rate_limit[ip]["requests"]
            if now - t < 3600
        ]
        # 全局周期清理：删除 1 小时无请求的 IP 条目，防止字典无限膨胀。
        # 关键：跳过当前 ip — 它在 check_rate_limit 顶部刚被初始化为空 list，
        # 若不跳过会被立即删掉，导致 check_rate_limit 后续访问 KeyError。
        if now - self._last_rate_limit_sweep > 300:
            stale = [
                ip_addr for ip_addr, data in self.rate_limit.items()
                if ip_addr != ip and not data["requests"]
            ]
            for ip_addr in stale:
                del self.rate_limit[ip_addr]
            self._last_rate_limit_sweep = now

    # ═══════════════════════════════════════════════════════════════
    # 图片预处理
    # ═══════════════════════════════════════════════════════════════

    @staticmethod
    def _clean_base64(data: str) -> str:
        """移除 data URI 前缀，保留纯 base64。"""
        if data.startswith("data:"):
            # data:image/png;base64,iVBOR...
            return data.split(",", 1)[1] if "," in data else data
        return data

    @staticmethod
    def _resize_base64_image(b64: str, max_size: int = 1024) -> str:
        """将 base64 图片缩放到 max_size 以内，返回 base64。"""
        try:
            img_data = base64.b64decode(b64)
            img = Image.open(io.BytesIO(img_data)).convert("RGB")
            w, h = img.size
            if w > max_size or h > max_size:
                ratio = min(max_size / w, max_size / h)
                new_size = (int(w * ratio), int(h * ratio))
                img = img.resize(new_size, Image.LANCZOS)
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            return base64.b64encode(buf.getvalue()).decode("utf-8")
        except Exception:
            return b64

    @staticmethod
    def _preprocess_sketch_for_controlnet(b64: str) -> str:
        """预处理草图以提升 ControlNet Scribble 效果。

        步骤:
        1. 缩放到 ≤1024
        2. 转灰度并对比度增强
        3. 自动检测背景：若是白底黑线（用户在白画布上画黑线），反相为黑底白线
           （ControlNet scribble 的 preprocessor 通常需要黑底白线）
        """
        try:
            from PIL import ImageFilter, ImageOps

            img_data = base64.b64decode(b64)
            img = Image.open(io.BytesIO(img_data)).convert("RGB")

            # 缩放到合理尺寸
            w, h = img.size
            if w > 1024 or h > 1024:
                ratio = min(1024 / w, 1024 / h)
                img = img.resize((int(w * ratio), int(h * ratio)), Image.LANCZOS)

            # 转灰度并去噪
            gray = img.convert("L")
            gray = gray.filter(ImageFilter.GaussianBlur(radius=0.5))
            gray = ImageOps.autocontrast(gray, cutoff=2)

            # 检测背景：采样四角 + 中心计算平均亮度
            pw, ph = gray.size
            samples = [
                gray.getpixel((0, 0)),
                gray.getpixel((pw - 1, 0)),
                gray.getpixel((0, ph - 1)),
                gray.getpixel((pw - 1, ph - 1)),
                gray.getpixel((pw // 2, ph // 2)),
            ]
            avg_corner = sum(samples[:4]) / 4
            # 四角平均亮度 > 200 → 白底，需要反相为黑底白线
            if avg_corner > 200:
                gray = ImageOps.invert(gray)

            processed = gray.convert("RGB")
            buf = io.BytesIO()
            processed.save(buf, format="PNG")
            return base64.b64encode(buf.getvalue()).decode("utf-8")
        except Exception:
            return b64

    @staticmethod
    def _parse_resolution(res_str: str) -> tuple[int, int]:
        """解析分辨率字符串 "1024x1024" → (1024, 1024)。"""
        try:
            w, h = res_str.split("x")
            return int(w), int(h)
        except Exception:
            return 1024, 1024

    @staticmethod
    def _fit_resolution_to_image(
        b64: str, target: tuple[int, int], step: int = 64
    ) -> tuple[int, int]:
        """根据输入图比例调整目标分辨率，避免 img2img 拉伸变形。

        保持目标分辨率的总像素量大致不变，但宽高比与输入图一致。
        输出尺寸对齐到 step 的倍数（SD 要求 8 的倍数，64 更稳）。
        """
        try:
            img = Image.open(io.BytesIO(base64.b64decode(b64)))
            sw, sh = img.size
            if sw <= 0 or sh <= 0:
                return target
            tw, th = target
            target_area = tw * th
            ratio = sw / sh
            new_h = int((target_area / ratio) ** 0.5)
            new_w = int(new_h * ratio)
            new_w = max(step, (new_w // step) * step)
            new_h = max(step, (new_h // step) * step)
            return new_w, new_h
        except Exception:
            return target

    # ═══════════════════════════════════════════════════════════════
    # 提示词构建 v2.2 — 针对国风3 / 墨心 等古风模型优化
    # ═══════════════════════════════════════════════════════════════

    # 通用正向质量标签
    QUALITY_POSITIVE = "masterpiece, best quality, ultra detailed"

    # 基础负向提示词（永远启用）
    QUALITY_NEGATIVE = (
        "low quality, worst quality, blurry, jpeg artifacts, lowres, "
        "watermark, text, signature, "
        # 排除非水墨风格
        "anime, cartoon, 3D, photorealistic, oil painting, "
        "thick paint, neon colors, oversaturated, "
        # 排除非传统介质
        "digital art, pixel art, vector"
    )

    # 排除人物的负向（仅当 prompt 没有人物意象时启用）
    # 用于对抗 GuoFeng3 等"国风二次元"模型默认偏向画仕女/人物的 bias
    # 用 SD WebUI 权重语法 (kw:N) 加强 — GuoFeng3 偏向画仕女，普通权重压不住。
    # 1.4-1.6 是经验区间，再高画面会崩。
    NO_HUMAN_NEGATIVE = (
        "(person:1.5), (people:1.5), (human:1.5), (woman:1.6), (girl:1.6), "
        "(hanfu:1.5), (hanfu girl:1.6), (lady:1.5), (figure:1.4), "
        "(face:1.4), (portrait:1.4), (anime character:1.4), "
        "man, boy, child, anatomy, hands, fingers"
    )

    # 翻译后出现这些英文关键词意味着 prompt 有人物意象，不应排除人物
    # 与 poem_translator.py 字典中的"人物"类条目对齐
    PEOPLE_KEYWORDS = (
        "person", "people", "human", "man ", "woman", "girl", "boy",
        "fisherman", "woodcutter", "shepherd", "scholar", "hermit",
        "monk", "priest", "beauty", "beautiful", "lady",
        "friend", "traveler", "guest", "wanderer", "soldier",
        "old man", "old woman", "old fisherman",
        "goddess", "immortal",
    )

    # 翻译后 prompt 含这些场景/环境词 → 用"山水画构图"锚撑起画面叙事；
    # 不含 → 用"单主体聚焦"锚，防止模型擅自添加山水背景。
    SCENE_KEYWORDS = (
        "mountain", "hill", "peak", "ridge", "cliff", "valley",
        "river", "lake", "stream", "waterfall", "water", "sea", "shore", "pond",
        "sky", "cloud", "mist", "fog", "rain", "snow", "moon", "sunset", "sunrise",
        "field", "plain", "grassland", "meadow", "prairie", "wilderness",
        "forest", "wood", "desert", "village", "temple", "pavilion", "bridge",
    )

    # 短 prompt 增强字典 — 关键意象的常见英文修饰词
    # 当用户只输入 1-3 词时，自动补充让画面更具象的提示
    _ENRICHMENT_MAP = {
        "tree":     "solitary ancient tree, gnarled trunk, branches reaching upward, foliage, central composition",
        "pine":     "ancient pine tree, weathered trunk, needle-covered branches, single specimen",
        "mountain": "majestic mountain peak, layered ridges, atmospheric perspective",
        "river":    "winding river, flowing water reflecting sky, distant shore",
        "moon":     "large bright moon, central in sky, glowing softly, surrounded by clouds",
        "boat":     "wooden boat with sail, on calm water, single subject",
        "bird":     "single bird in flight, wings spread, clear silhouette",
        "crane":    "elegant crane with long legs, white plumage, single subject",
        "bamboo":   "bamboo grove, slender stalks, tapered leaves, vertical composition",
        "lotus":    "lotus flower on water, broad green leaves, single bloom",
        "flower":   "blooming flower, clear petals, central focus, branches",
        "snow":     "falling snowflakes, white scattered specks, cold winter atmosphere",
        "rain":     "fine rain streaks, misty atmosphere, soft tones",
        "cloud":    "drifting clouds, ethereal layered shapes, soft edges",
        "house":    "traditional Chinese dwelling, tiled roof, garden, peaceful",
        "bridge":   "arched stone bridge, over water, traditional design",
        "pagoda":   "tall pagoda, multiple eaves, vertical composition",
        "grass":    "vast grassland, swaying grass, golden plain, expansive meadow, horizon",
        "grassland": "endless prairie, wild grass swaying, golden meadow, expansive plain",
        "plain":    "vast open plain, golden grasses, distant horizon, expansive landscape",
        "wilderness": "wild untamed landscape, scattered vegetation, open vista",
        "withered": "withered yellow grass, sparse foliage, autumn melancholy, dry earth tones",
        "flourishing": "verdant lush growth, abundant greenery, vital life force",
    }

    def _enrich_sparse_prompt(self, translated: str) -> str:
        """Build an enrichment string for sparse prompts.

        Looks at each comma-separated keyword and appends the first matching
        entry from _ENRICHMENT_MAP. Caps at 2 enrichments to avoid prompt
        bloat (CLIP has a 77-token limit).
        """
        words = [w.strip().lower() for w in translated.split(",") if w.strip()]
        additions = []
        for w in words:
            # 取关键词最后一个英文单词（"old fisherman" → "fisherman"），便于匹配
            last = w.split()[-1] if w.split() else w
            if last in self._ENRICHMENT_MAP:
                additions.append(self._ENRICHMENT_MAP[last])
                if len(additions) >= 2:
                    break
        return ", ".join(additions)

    # 检测是否为古风专用模型
    def _is_chinese_model(self) -> bool:
        return _matches_chinese_model(self._sd_current_model or "")

    def _compose_prompt(
        self, sketch_image: Optional[str], prompt: str, style: str,
        negative_prompt: Optional[str] = None
    ) -> Dict[str, str]:
        """构建 SD 正/负向提示词 v2.3。

        策略：
        - 中文 prompt → 自动翻译成英文意象关键词（CLIP encoder 不懂中文）
        - 古风模型（国风3/墨心等）：使用模型原生 trigger word + 简洁描述
        - 非古风模型：追加 Chinese painting 相关描述作为补偿
        """
        prompt_text = prompt.strip() if prompt else ""
        polished_by_llm = False

        # 中文 → 英文意象（SD 的 CLIP encoder 不理解中文）
        if prompt_text and contains_chinese(prompt_text):
            # 优先 LLM 克制润色（更懂意境，会补 1-2 个相关氛围元素）。
            # 未配置 LLM_API_KEY / 调用失败 → 自动降级到本地词表，不影响生图。
            polished = polish_poem_to_imagery(prompt_text)
            if polished:
                print(f"[SD] LLM polished: {prompt_text!r} → {polished!r}")
                prompt_text = polished
                polished_by_llm = True
            else:
                translated, untranslated = translate_imagery(prompt_text)
                if translated:
                    print(f"[SD] Translated Chinese prompt: {prompt_text!r} → {translated!r}")
                    if untranslated:
                        print(f"[SD] Unmapped chars (kept as-is, may be ignored by CLIP): {untranslated}")
                    prompt_text = translated
                else:
                    print(f"[SD] Chinese prompt has no recognized imagery, sending as-is: {prompt_text!r}")

        # Prompt 增强（仅词表路径需要；LLM 润色已自带意境氛围，跳过避免堆砌）
        if prompt_text and not polished_by_llm:
            # 过短 prompt（≤3 关键词）注入具象提示，否则会被风格词主导成抽象泼墨
            keyword_count = len([k for k in prompt_text.split(",") if k.strip()])
            if keyword_count <= 3:
                enrichment = self._enrich_sparse_prompt(prompt_text)
                if enrichment:
                    print(f"[SD] Sparse prompt ({keyword_count} kws) → enriched with: {enrichment!r}")
                    prompt_text = f"{prompt_text}, {enrichment}"

            # 辽远意境构图：含"远/天际/辽阔"类意象时，引导大留白+小主体构图
            _lower = prompt_text.lower()
            if any(w in _lower for w in ("distant", "horizon", "vanishing", "vast", "endless", "far away")):
                prompt_text += ", vast open composition, expansive negative space, small subject in the distance"
                print("[SD] Distance imagery detected → vast composition hint added")

        has_sketch = bool(sketch_image and len(sketch_image) > 100)
        has_user_prompt = bool(prompt_text)
        chinese_model = self._is_chinese_model()
        style_data = self._style_prompts(style, has_prompt=has_user_prompt)

        # 智能判断：prompt 是否含人物意象（只算一次，正向/负向都用）
        # 先剔除否定式短语 — LLM 常输出 "no human trace"/"no people"（无人意境），
        # 简单子串匹配会把 "human" 误判成"有人物"，反而放行人物并撤掉反人物负向
        # （实测"万径人踪灭"因此画出一堆人形）。
        prompt_lower = prompt_text.lower()
        _people_check = prompt_lower
        for _neg in ("no human", "no people", "no person", "no figure", "no one",
                     "without people", "without human", "uninhabited", "deserted", "devoid"):
            _people_check = _people_check.replace(_neg, "")
        has_people = any(kw in _people_check for kw in self.PEOPLE_KEYWORDS)

        # ── 构建正向提示词 ──
        if has_people:
            landscape_anchor = "traditional Chinese painting, classical scene"
        elif has_user_prompt:
            # 用户给了具体内容：只压人物，不强加"纯风景"。
            # 之前的 (pure scenery:1.4) 会把用户主体一起抹掉 → 画面只剩山水或
            # 被 GuoFeng 仕女偏好填回人物。
            # 条件场景锚（核心："内容跟随 prompt"）：
            #   prompt 提到山/水/雨等场景词 → 山水画构图锚，撑起画面叙事
            #     （否则"空山新雨后"会退化成装饰纹样、"鱼在水中"画不出水）；
            #   纯主体（荷花/鲤鱼）→ 单主体聚焦，杜绝擅自加山水。
            has_scene = any(kw in prompt_lower for kw in self.SCENE_KEYWORDS)
            if has_scene:
                if style == "classical":
                    # 古典+山水诗：青绿山水（实测唯一能让工笔重彩出正经
                    # 山水画而非 3D 实景/装饰纹样的锚）
                    landscape_anchor = (
                        "(no people:1.4), (青绿山水:1.4), "
                        "(blue-green landscape painting:1.3), scenic composition"
                    )
                else:
                    landscape_anchor = "(no people:1.4), scenic landscape painting composition, atmospheric natural setting"
            else:
                # 纯主体：主体为焦点 + 极简意境衬托（用户要"画个鸟也有点其余的东西"，
                # 但 minimal/poetic 限定它克制、不喧宾夺主、不冒无关物）
                landscape_anchor = "(no people:1.4), subject as clear focal point, minimal poetic background, atmospheric negative space"
        else:
            # 无用户主体：强力锚定纯山水；GuoFeng3 默认偏好仕女，需重权强压
            landscape_anchor = "(Chinese landscape painting:1.3), (pure scenery:1.4), (no people:1.5), mountain water nature, empty composition"

        # 用户主体放最前并加权 1.4 —— 比 landscape_anchor / 风格预设更靠前、更重，
        # 让"鸟/松/舟"成为画面主体，而非被山水或仕女偏好淹没。
        prompt_segment = f"({prompt_text}:1.4), " if has_user_prompt else ""

        if chinese_model:
            # 国风3 / 墨心 等专用模型：用户内容先行 → 质量 → 锚定 → 风格
            positive = (
                f"{prompt_segment}"
                f"{self.QUALITY_POSITIVE}, "
                f"{landscape_anchor}, "
                f"{style_data['positive']}"
            )
        else:
            # 通用 SD 模型：需要追加 Chinese painting 上下文
            context = "traditional Chinese ink painting, ancient Chinese art style"
            tail = "" if has_user_prompt else ", elegant composition, classical Chinese aesthetic"
            positive = (
                f"{prompt_segment}"
                f"{self.QUALITY_POSITIVE}, "
                f"{context}, "
                f"{style_data['positive']}"
                f"{tail}"
            )

        # 草图模式额外强调（线稿转画面）
        if has_sketch:
            positive += ", detailed lineart to painting, clean background"
            # MoXin 在 ControlNet 模式下 0.5 仍会带出册页边框/流苏伪影
            # （草图边缘线被 LoRA 的装裱先验解读成画框），降到 0.4；
            # 文生图无此干扰，保持 0.5 的浓水墨笔触。
            positive = positive.replace("<lora:MoXinV1:0.5>", "<lora:MoXinV1:0.4>")

        # ── 构建负向提示词 ──
        base_neg = negative_prompt.strip() if negative_prompt else style_data.get("negative", "")
        parts = [self.QUALITY_NEGATIVE]
        if base_neg:
            parts.append(base_neg)

        if has_people:
            print("[SD] People imagery detected → allowing humans in output")
        else:
            print("[SD] No people imagery detected → suppressing human in negative")
            parts.append(self.NO_HUMAN_NEGATIVE)

        return {"positive": positive, "negative": ", ".join(parts)}

    def _style_prompts(self, style: str, has_prompt: bool = False) -> Dict[str, str]:
        """返回各风格的 SD 提示词片段。

        针对国风3/墨心模型优化的简洁关键词。
        无用户 prompt 时注入随机古风场景。
        风格定义统一来自模块级 STYLE_PROMPTS（router/_style_prompts 复用同一份）。
        """
        if has_prompt:
            return STYLE_PROMPTS.get(style, STYLE_PROMPTS["ink"])

        # ── 无用户输入：随机注入古风场景 ──
        SCENES = {
            "ink": [
                "misty mountains, winding river, solitary boat, pine trees, pavilion by waterfall",
                "bamboo in fog, stone bridge, crane by pond, temple on distant hill",
                "plum blossoms on branch, full moon over lake, snowy peaks, scholar figure",
            ],
            "classical": [
                "palace with flying eaves, peony garden, maidens in silk robes, golden sunset",
                "mountain river scroll, travelers on horse crossing bridge, sea of clouds",
                "celestial palace above clouds, phoenix, golden light, auspicious",
            ],
            "modern": [
                "ink elements in white space, red seal stamp, minimalist, gradient background",
                "traditional motifs as graphic design, bold calligraphy, pastel tones",
            ],
            "abstract": [
                "ink dissolving into birds, void forming mountains, zen calm",
                "layered translucent color fields, dreamlike landscape, poetic emptiness",
            ],
        }

        base = STYLE_PROMPTS.get(style, STYLE_PROMPTS["ink"])
        scenes = SCENES.get(style, SCENES["ink"])
        scene = random.choice(scenes)

        return {
            "positive": f"{base['positive']}, {scene}",
            "negative": base["negative"],
        }


# ── 单例 ──
ai_service = AIImageService()
