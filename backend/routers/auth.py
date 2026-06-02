import re
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from datetime import timedelta, datetime
import random
import string
import time

from database import get_db
from models import User
from schemas import User as UserSchema, Token, SendCodeRequest, SendCodeResponse, PhoneLogin, PhoneRegister
from security import (
    create_access_token,
    ACCESS_TOKEN_EXPIRE_MINUTES
)

router = APIRouter()

# 中国大陆手机号：1[3-9]xxxxxxxxx
_PHONE_RE = re.compile(r"^1[3-9]\d{9}$")

# 内存中的验证码存储: phone -> {"code": "123456", "expires_at": datetime}
verification_codes: dict[str, dict] = {}
_last_codes_sweep: float = 0.0


def _sweep_expired_codes() -> None:
    """周期清理已过期的验证码，防止字典无界增长。"""
    global _last_codes_sweep
    now = time.time()
    if now - _last_codes_sweep < 300:  # 5 分钟扫一次
        return
    _last_codes_sweep = now
    now_dt = datetime.utcnow()
    expired = [p for p, s in verification_codes.items() if s["expires_at"] < now_dt]
    for p in expired:
        del verification_codes[p]


def _real_client_ip(request: Request) -> str:
    fwd = request.headers.get("x-forwarded-for")
    if fwd:
        return fwd.split(",")[0].strip()
    real = request.headers.get("x-real-ip")
    if real:
        return real.strip()
    return request.client.host if request.client else "unknown"


# ── 认证接口速率限制 ──
_auth_rate_limit: dict[str, list[float]] = {}
_AUTH_MAX_PER_MINUTE = 5       # 每分钟最多 5 次认证请求
_AUTH_MAX_PER_HOUR = 20        # 每小时最多 20 次
_auth_last_sweep: float = 0.0

def _check_auth_rate_limit(ip: str) -> bool:
    """检查认证接口速率限制，返回 True 表示允许。"""
    global _auth_last_sweep
    now = time.time()
    if ip not in _auth_rate_limit:
        _auth_rate_limit[ip] = []
    # 清理当前 IP 旧记录
    _auth_rate_limit[ip] = [t for t in _auth_rate_limit[ip] if now - t < 3600]
    minute_reqs = [t for t in _auth_rate_limit[ip] if now - t < 60]
    if len(minute_reqs) >= _AUTH_MAX_PER_MINUTE:
        return False
    if len(_auth_rate_limit[ip]) >= _AUTH_MAX_PER_HOUR:
        return False
    _auth_rate_limit[ip].append(now)
    # 全局清理：删除空 IP 条目
    if now - _auth_last_sweep > 300:
        _auth_last_sweep = now
        stale = [k for k, v in _auth_rate_limit.items() if not v]
        for k in stale:
            del _auth_rate_limit[k]
    return True


def _validate_phone(phone: str) -> str:
    """校验并返回标准化手机号。"""
    phone = phone.strip()
    if not _PHONE_RE.match(phone):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="请输入有效的11位手机号（1[3-9]开头）"
        )
    return phone


def _verify_code(phone: str, code: str, error_status: int) -> None:
    """校验验证码并消费（一次性）。失败抛 HTTPException。"""
    stored = verification_codes.get(phone)
    if not stored:
        raise HTTPException(status_code=error_status, detail="请先获取验证码")
    if datetime.utcnow() > stored["expires_at"]:
        del verification_codes[phone]
        raise HTTPException(status_code=error_status, detail="验证码已过期，请重新获取")
    if stored["code"] != code:
        raise HTTPException(status_code=error_status, detail="验证码错误")
    del verification_codes[phone]


def generate_code() -> str:
    return ''.join(random.choices(string.digits, k=6))


@router.post("/send-code", response_model=SendCodeResponse)
async def send_code(payload: SendCodeRequest, request: Request):
    """发送手机验证码（开发模式下打印到控制台）"""
    _sweep_expired_codes()
    if not _check_auth_rate_limit(_real_client_ip(request)):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="请求过于频繁，请稍后再试"
        )
    phone = _validate_phone(payload.phone)
    # 同一手机号 60 秒内不允许重发（防短信轰炸）
    existing = verification_codes.get(phone)
    if existing:
        cooldown = (existing["expires_at"] - datetime.utcnow()).total_seconds()
        # 剩余 > 4 分钟说明刚发了不到 1 分钟
        if cooldown > 4 * 60:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="验证码已发送，请勿频繁请求"
            )
    code = generate_code()
    verification_codes[phone] = {
        "code": code,
        "expires_at": datetime.utcnow() + timedelta(minutes=5)
    }
    # 开发环境：打印验证码到控制台
    print(f"\n{'='*50}")
    print(f"  手机号: {phone}")
    print(f"  验证码: {code}")
    print(f"  有效期: 5分钟")
    print(f"{'='*50}\n")
    return SendCodeResponse(success=True, message="验证码已发送（开发模式：请查看后端控制台）")


@router.post("/login", response_model=Token)
async def login(payload: PhoneLogin, request: Request, db: Session = Depends(get_db)):
    """手机号 + 验证码登录"""
    _sweep_expired_codes()
    if not _check_auth_rate_limit(_real_client_ip(request)):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="请求过于频繁，请稍后再试"
        )
    phone = _validate_phone(payload.phone)
    code = payload.code.strip()

    _verify_code(phone, code, status.HTTP_401_UNAUTHORIZED)

    # 查找或创建用户
    db_user = db.query(User).filter(User.phone == phone).first()
    if not db_user:
        # 新用户自动注册
        db_user = User(
            phone=phone,
            username=phone,
            hashed_password=None
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    # sub 用 user.id 字符串（用户改名/手机号变更后 token 仍能解析）
    access_token = create_access_token(
        data={"sub": str(db_user.id)}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/register", response_model=UserSchema)
async def register(payload: PhoneRegister, request: Request, db: Session = Depends(get_db)):
    """手机号注册"""
    _sweep_expired_codes()
    if not _check_auth_rate_limit(_real_client_ip(request)):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="请求过于频繁，请稍后再试"
        )
    phone = _validate_phone(payload.phone)
    code = payload.code.strip()

    # 检查是否已注册
    existing = db.query(User).filter(User.phone == phone).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该手机号已注册，请直接登录"
        )

    _verify_code(phone, code, status.HTTP_400_BAD_REQUEST)

    db_user = User(
        phone=phone,
        username=payload.username or phone,
        hashed_password=None
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user
