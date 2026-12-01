"""鉴权相关：密码哈希、JWT 签发与校验、当前用户依赖。"""
import datetime

import bcrypt
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from .config import JWT_ALGORITHM, SECRET_KEY, TOKEN_EXPIRE_MINUTES
from .database import get_db
from .models import User

# HTTPBearer 只负责从 Authorization 头里解析 Bearer token，不强制抛 401
bearer = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    """bcrypt 加盐哈希：每次随机盐不同，同一密码两次哈希结果也不同。"""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """校验输入密码是否匹配库内哈希，返回布尔值，不抛异常。"""
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def create_token(user_id: int) -> str:
    """签发 JWT：sub 存用户 id，exp 存过期时间，iat 存签发时间。"""
    now = datetime.datetime.now(datetime.timezone.utc)
    payload = {
        "sub": str(user_id),
        "exp": now + datetime.timedelta(minutes=TOKEN_EXPIRE_MINUTES),
        "iat": now,
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=JWT_ALGORITHM)


def decode_token(token: str) -> int:
    """解析并校验 token，返回用户 id；过期或无效统一按 401 处理。"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[JWT_ALGORITHM])
        return int(payload["sub"])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="登录已过期，请重新登录")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="登录无效，请重新登录")


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    """接口依赖：受保护接口注入这个依赖，就拿到当前登录用户。"""
    if credentials is None:
        raise HTTPException(status_code=401, detail="未登录")
    user_id = decode_token(credentials.credentials)
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="用户不存在")
    return user
