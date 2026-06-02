import re
import time
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from database import get_db
from models import User
from schemas import PhoneLogin, PhoneRegister, Token, User as UserSchema
from security import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    create_access_token,
    get_password_hash,
    verify_password,
)

router = APIRouter()

# 中国大陆手机号：1[3-9]xxxxxxxxx
_PHONE_RE = re.compile(r"^1[3-9]\d{9}$")
# 密码：6-64 位（不限字符集，前端可补强）
_PASSWORD_MIN = 6
_PASSWORD_MAX = 64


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
_AUTH_MAX_PER_MINUTE = 5
_AUTH_MAX_PER_HOUR = 20
_auth_last_sweep: float = 0.0


def _check_auth_rate_limit(ip: str) -> bool:
    """检查认证接口速率限制，返回 True 表示允许。"""
    global _auth_last_sweep
    now = time.time()
    if ip not in _auth_rate_limit:
        _auth_rate_limit[ip] = []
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
    phone = phone.strip()
    if not _PHONE_RE.match(phone):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="请输入有效的11位手机号（1[3-9]开头）",
        )
    return phone


def _validate_password(password: str) -> str:
    if not isinstance(password, str):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="密码格式错误")
    if not (_PASSWORD_MIN <= len(password) <= _PASSWORD_MAX):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"密码长度需在 {_PASSWORD_MIN}–{_PASSWORD_MAX} 位之间",
        )
    return password


@router.post("/login", response_model=Token)
async def login(payload: PhoneLogin, request: Request, db: Session = Depends(get_db)):
    """手机号 + 密码登录"""
    if not _check_auth_rate_limit(_real_client_ip(request)):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="请求过于频繁，请稍后再试",
        )
    phone = _validate_phone(payload.phone)
    password = payload.password

    db_user = db.query(User).filter(User.phone == phone).first()
    # 旧版本验证码登录的用户没有密码 → 提示重新注册
    if db_user and not db_user.hashed_password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="该账号未设置密码，请重新注册",
        )
    if not db_user or not verify_password(password, db_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="手机号或密码错误",
        )

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(db_user.id)}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/register", response_model=UserSchema)
async def register(payload: PhoneRegister, request: Request, db: Session = Depends(get_db)):
    """手机号 + 密码注册"""
    if not _check_auth_rate_limit(_real_client_ip(request)):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="请求过于频繁，请稍后再试",
        )
    phone = _validate_phone(payload.phone)
    password = _validate_password(payload.password)

    existing = db.query(User).filter(User.phone == phone).first()
    if existing:
        # 旧版本以验证码注册的账号 hashed_password 为 NULL，
        # 允许此次注册补设密码，避免手机号被占用却无法登录
        if existing.hashed_password is None:
            existing.hashed_password = get_password_hash(password)
            if payload.username:
                existing.username = payload.username
            db.commit()
            db.refresh(existing)
            return existing
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该手机号已注册，请直接登录",
        )

    db_user = User(
        phone=phone,
        username=payload.username or phone,
        hashed_password=get_password_hash(password),
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user
