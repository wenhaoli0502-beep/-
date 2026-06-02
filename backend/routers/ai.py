import os

from fastapi import APIRouter, Depends, HTTPException, status, Request
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List

from services.ai_service import ai_service, STYLE_PROMPTS
from security import get_current_active_user
from models import User

_DEBUG_ENABLED = os.getenv("AI_DEBUG_PROMPT", "false").lower() == "true"

# sketch_image 是 base64 字符串，限制 ~16MB（约 12MB 原图），防 OOM
_MAX_SKETCH_B64_LEN = int(os.getenv("MAX_SKETCH_B64_LEN", str(16 * 1024 * 1024)))
_MAX_PROMPT_LEN = 2000

router = APIRouter()


def _real_client_ip(request: Request) -> str:
    """优先读 X-Forwarded-For / X-Real-IP，回退到 request.client.host。"""
    fwd = request.headers.get("x-forwarded-for")
    if fwd:
        # X-Forwarded-For 可能是 "client, proxy1, proxy2"
        return fwd.split(",")[0].strip()
    real = request.headers.get("x-real-ip")
    if real:
        return real.strip()
    return request.client.host if request.client else "unknown"


class ImageGenerationRequest(BaseModel):
    sketch_image: Optional[str] = Field(default=None, max_length=_MAX_SKETCH_B64_LEN)
    prompt: str = Field(default="", max_length=_MAX_PROMPT_LEN)
    style: str = "ink"
    negative_prompt: Optional[str] = Field(default=None, max_length=_MAX_PROMPT_LEN)
    params: Optional[Dict[str, Any]] = None


class ImageGenerationResponse(BaseModel):
    success: bool
    images: Optional[List[str]] = None
    image: Optional[str] = None
    seed: Optional[int] = None
    params: Optional[Dict[str, Any]] = None
    info: Optional[str] = None
    error: Optional[str] = None
    cached: Optional[bool] = None
    warning: Optional[str] = None


@router.post("/generate", response_model=ImageGenerationResponse)
async def generate_image(
    request: Request,
    payload: ImageGenerationRequest,
    current_user: User = Depends(get_current_active_user),
):
    """Generate image in ancient style. 需要登录。"""
    client_ip = _real_client_ip(request)

    if not ai_service.check_rate_limit(client_ip):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="请求过于频繁，请稍后再试"
        )

    try:
        result = await ai_service.generate_ancient_style_image(
            sketch_image=payload.sketch_image,
            prompt=payload.prompt,
            style=payload.style,
            negative_prompt=payload.negative_prompt,
            params=payload.params,
        )
        if not result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=result.get("error", "image generation failed"),
            )
        return ImageGenerationResponse(**result)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"generation failed: {str(e)}",
        )


@router.get("/progress")
async def get_progress(_: User = Depends(get_current_active_user)):
    """轮询 SD WebUI 当前任务进度。前端用于显示百分比/ETA。"""
    return await ai_service.get_progress()


@router.get("/config")
async def get_ai_config():
    """Get AI generation service config and current status."""
    # Trigger a fresh health check (with 30s cache internally)
    await ai_service._ensure_sd_webui_available()
    service_status = ai_service.get_service_status()
    available_models = ai_service.get_available_models()

    return {
        "service_type": "sd_webui",
        "available": service_status["available"],
        "status_reason": service_status["reason"],
        "current_model": service_status.get("current_model", ""),
        "supported_styles": list(STYLE_PROMPTS.keys()),
        "default_params": {
            "steps": 30,
            "cfg": 7.5,
            "denoising": 0.75,
            "max_batch_size": 1,
        },
        "available_models": available_models,
    }

@router.get("/models")
async def get_available_models():
    """Get available AI models for image generation."""
    available_models = ai_service.get_available_models()
    return {"models": available_models}


@router.post("/debug-prompt")
async def debug_prompt(payload: ImageGenerationRequest):
    """调试端点：返回构建的完整 prompt，不实际生成图片（需 AI_DEBUG_PROMPT=true）。"""
    if not _DEBUG_ENABLED:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    prompt_data = ai_service._compose_prompt(
        sketch_image=payload.sketch_image,
        prompt=payload.prompt,
        style=payload.style,
        negative_prompt=payload.negative_prompt,
    )
    return {
        "positive": prompt_data["positive"],
        "negative": prompt_data["negative"],
        "style": payload.style,
        "has_sketch": bool(payload.sketch_image and len(payload.sketch_image) > 100),
        "has_user_prompt": bool(payload.prompt and payload.prompt.strip()),
    }


# 风格的中文名映射（前端展示用）
_STYLE_DISPLAY_NAMES = {
    "ink": "水墨风",
    "classical": "古典长卷",
    "modern": "现代拼贴",
    "abstract": "氛围抽象",
}


@router.get("/presets")
async def get_prompt_presets():
    """Get prompt presets. 风格定义来自 STYLE_PROMPTS（与生图同源）。"""
    styles = {
        sid: {
            "name": _STYLE_DISPLAY_NAMES.get(sid, sid),
            "positive": sdata["positive"],
            "negative": sdata["negative"],
        }
        for sid, sdata in STYLE_PROMPTS.items()
    }
    return {
        "styles": styles,
        "common_elements": [
            "misty mountains",
            "ancient architecture",
            "pine trees",
            "bamboo",
            "plum blossoms",
            "lotus flowers",
            "clouds and fog",
            "scholar's rock",
            "waterfall",
            "moonlight",
        ],
        "quality_tags": [
            "masterpiece",
            "best quality",
            "highly detailed",
            "artistic",
            "elegant",
        ],
        "param_presets": [
            {
                "id": "fast",
                "name": "快速预览",
                "params": {
                    "sampler": "Euler a",
                    "steps": 15,
                    "cfg": 7.0,
                    "denoising": 0.65,
                },
            },
            {
                "id": "balanced",
                "name": "平衡质量",
                "params": {
                    "sampler": "DPM++ 2M Karras",
                    "steps": 30,
                    "cfg": 7.5,
                    "denoising": 0.75,
                },
            },
            {
                "id": "high",
                "name": "极致质量",
                "params": {
                    "sampler": "DPM++ 2M Karras",
                    "steps": 50,
                    "cfg": 8.5,
                    "denoising": 0.85,
                },
            },
        ],
    }
