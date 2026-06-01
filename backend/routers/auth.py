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

# 内存中的验证码存储: phone -> {"code": "123456", "expires_at": datetime}
verification_codes = {}

# ── 认证接口速率限制 ──
_auth_rate_limit: dict[str, list[float]] = {}
_AUTH_MAX_PER_MINUTE = 5       # 每分钟最多 5 次认证请求
_AUTH_MAX_PER_HOUR = 20        # 每小时最多 20 次

def _check_auth_rate_limit(ip: str) -> bool:
    """检查认证接口速率限制，返回 True 表示允许。"""
    now = time.time()
    if ip not in _auth_rate_limit:
        _auth_rate_limit[ip] = []
    # 清理旧记录
    _auth_rate_limit[ip] = [t for t in _auth_rate_limit[ip] if now - t < 3600]
    minute_reqs = [t for t in _auth_rate_limit[ip] if now - t < 60]
    if len(minute_reqs) >= _AUTH_MAX_PER_MINUTE:
        return False
    if len(_auth_rate_limit[ip]) >= _AUTH_MAX_PER_HOUR:
        return False
    _auth_rate_limit[ip].append(now)
    return True

def generate_code() -> str:
    return ''.join(random.choices(string.digits, k=6))

@router.post("/send-code", response_model=SendCodeResponse)
async def send_code(payload: SendCodeRequest, request: Request):
    """发送手机验证码（开发模式下打印到控制台）"""
    if not _check_auth_rate_limit(request.client.host):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="请求过于频繁，请稍后再试"
        )
    phone = payload.phone.strip()
    if not phone or len(phone) != 11 or not phone.startswith('1'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="请输入有效的11位手机号"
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
    if not _check_auth_rate_limit(request.client.host):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="请求过于频繁，请稍后再试"
        )
    phone = payload.phone.strip()
    code = payload.code.strip()

    # 验证验证码
    stored = verification_codes.get(phone)
    if not stored:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="请先获取验证码"
        )
    if datetime.utcnow() > stored["expires_at"]:
        del verification_codes[phone]
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="验证码已过期，请重新获取"
        )
    if stored["code"] != code:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="验证码错误"
        )

    # 验证码正确，删除已使用的验证码
    del verification_codes[phone]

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
    access_token = create_access_token(
        data={"sub": db_user.username or phone}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/register", response_model=UserSchema)
async def register(payload: PhoneRegister, request: Request, db: Session = Depends(get_db)):
    """手机号注册"""
    if not _check_auth_rate_limit(request.client.host):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="请求过于频繁，请稍后再试"
        )
    phone = payload.phone.strip()
    code = payload.code.strip()

    # 检查是否已注册
    existing = db.query(User).filter(User.phone == phone).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该手机号已注册，请直接登录"
        )

    # 验证验证码
    stored = verification_codes.get(phone)
    if not stored:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="请先获取验证码"
        )
    if datetime.utcnow() > stored["expires_at"]:
        del verification_codes[phone]
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="验证码已过期，请重新获取"
        )
    if stored["code"] != code:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="验证码错误"
        )

    del verification_codes[phone]

    db_user = User(
        phone=phone,
        username=payload.username or phone,
        hashed_password=None
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user
