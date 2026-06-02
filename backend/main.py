from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from dotenv import load_dotenv
import logging
import os

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger('poem-painting')

app = FastAPI(
    title="诗词绘画辅助系统 API",
    description="AI 诗词绘画辅助系统的后端 API",
    version="1.0.0"
)

origins = [
    os.getenv("FRONTEND_URL", "http://localhost:5173"),
    "http://localhost:5173",
    "http://localhost:5174",
    "http://localhost:5175",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:5174",
    "http://127.0.0.1:5175",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    # allow_credentials=True 时 W3C 规范要求 methods/headers 不能是 wildcard。
    # 显式列出以兼容严格 CORS 实现的浏览器。
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=[
        "Authorization",
        "Content-Type",
        "Accept",
        "Origin",
        "X-Requested-With",
        "X-Forwarded-For",
        "X-Real-IP",
    ],
)

@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "img-src 'self' data: blob: https:; "
        "script-src 'self'; "
        "style-src 'self' 'unsafe-inline'; "
        "media-src 'self';"
        "connect-src 'self' http://127.0.0.1:* http://localhost:*;"
    )
    return response

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception on {request.method} {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "服务器内部错误，请稍后重试"}
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"detail": "数据验证错误", "errors": exc.errors()}
    )

# 启动时确保数据库表存在并幂等灌入种子数据
# （否则 /api/learning /api/gallery /api/resources 会因表不存在而 500）
@app.on_event("startup")
def _ensure_seed_data():
    if os.getenv("SKIP_AUTO_SEED", "").lower() == "true":
        return
    try:
        from database import Base, engine
        Base.metadata.create_all(bind=engine)
        from seed.learning import seed as seed_learning
        from seed.gallery import seed as seed_gallery
        from seed.resources import seed as seed_resources
        seed_learning()
        seed_gallery()
        seed_resources()
    except Exception as exc:  # 启动失败不该 crash 整个 app
        logger.warning(f"自动 seed 失败（可忽略）: {exc}")


@app.get("/")
async def root():
    return {"message": "诗词绘画辅助系统 API", "version": "1.0.0", "docs": "/docs"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

from routers import auth, users, gallery, ai, history, learning, resources
app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(users.router, prefix="/api/users", tags=["用户"])
app.include_router(gallery.router, prefix="/api/gallery", tags=["画廊"])
app.include_router(ai.router, prefix="/api/ai", tags=["AI生成"])
app.include_router(history.router)
app.include_router(learning.router, prefix="/api/learning", tags=["学习"])
app.include_router(resources.router, prefix="/api/resources", tags=["资源"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
        reload=True,
        timeout_keep_alive=120,
        log_level="info"
    )
