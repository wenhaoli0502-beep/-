import os

from fastapi import APIRouter, HTTPException, status, Request
from pydantic import BaseModel
from typing import Optional, Dict, Any, List

from services.ai_service import ai_service

_DEBUG_ENABLED = os.getenv("AI_DEBUG_PROMPT", "false").lower() == "true"

router = APIRouter()


class ImageGenerationRequest(BaseModel):
    sketch_image: Optional[str] = None
    prompt: str = ""
    style: str = "ink"
    negative_prompt: Optional[str] = None
    params: Optional[Dict[str, Any]] = None


class ImageGenerationResponse(BaseModel):
    success: bool
    images: Optional[List[str]] = None
    image: Optional[str] = None
    seed: Optional[int] = None
    params: Optional[Dict[str, Any]] = None
    info: Optional[str] = None
    error: Optional[str] = None


@router.post("/generate", response_model=ImageGenerationResponse)
async def generate_image(request: Request, payload: ImageGenerationRequest):
    """Generate image in ancient style."""
    # 获取请求的 IP 地址
    client_ip = request.client.host
    
    # 检查速率限制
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
        "supported_styles": ["ink", "classical", "modern", "abstract"],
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


@router.get("/presets")
async def get_prompt_presets():
    """Get prompt presets."""
    return {
        "styles": {
            "ink": {
                "name": "水墨风",
                "positive": "traditional Chinese ink wash painting, shuimo style, minimalist, elegant, black and white with subtle colors, misty atmosphere",
                "negative": "photorealistic, modern, 3d, cartoon, anime, low quality, blurry, distorted, ugly",
            },
            "classical": {
                "name": "古典长卷",
                "positive": "traditional Chinese painting, long scroll style, gongbi technique, meticulous details, rich colors, gold and green landscape",
                "negative": "modern, abstract, sketchy, low quality, blurry, distorted",
            },
            "modern": {
                "name": "现代拼贴",
                "positive": "contemporary Chinese art, modern collage, mixed media, innovative composition, artistic",
                "negative": "traditional, photorealistic, low quality, blurry",
            },
            "abstract": {
                "name": "氛围抽象",
                "positive": "abstract expressionism, atmospheric, moody, poetic, minimalist, zen-like",
                "negative": "realistic, figurative, photographic, low quality",
            },
        },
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
