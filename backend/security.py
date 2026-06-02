from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from dotenv import load_dotenv
import os
import secrets

from database import get_db
from models import User
from schemas import TokenData

load_dotenv()

# SECRET_KEY: 优先从环境变量读取；未设置时生成随机密钥（每次重启变化，仅适合开发）
_raw_key = os.getenv("SECRET_KEY")
if _raw_key and _raw_key not in (
    "your-secret-key-for-development-only",
    "your-super-secret-key-change-this-in-production",
    "change-me",
):
    SECRET_KEY = _raw_key
else:
    SECRET_KEY = secrets.token_urlsafe(32)
    if _raw_key:
        print("[WARNING] SECRET_KEY 使用了示例值，已自动替换为随机密钥。请在 .env 中设置强随机 SECRET_KEY。")

ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

# 使用 pbkdf2_sha256：纯 Python 实现，避免 passlib + bcrypt 5.x 自检不兼容
# （bcrypt 5 拒绝 >72 字节密码，而 passlib 1.7 的内部 detect_wrap_bug 用了长测试密码）
# 同时把 bcrypt 列为 deprecated，使老 hash 仍可验证（向下兼容历史用户）
pwd_context = CryptContext(schemes=["pbkdf2_sha256", "bcrypt"], deprecated="auto")
security = HTTPBearer()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无法验证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        sub: str = payload.get("sub")
        if sub is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    # 新 token：sub 是 user.id（数字字符串）
    # 旧 token：sub 是 username — 向下兼容，按 username 查
    user = None
    if sub.isdigit():
        user = db.query(User).filter(User.id == int(sub)).first()
    if user is None:
        user = db.query(User).filter(User.username == sub).first()
    if user is None:
        raise credentials_exception
    return user

async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    return current_user
