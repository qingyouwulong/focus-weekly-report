"""请求与响应的数据模型（Pydantic）。参数校验放在后端，前端校验只能当体验优化。"""
import re

from pydantic import BaseModel, Field, field_validator

# 用户名：3-32 位，字母数字下划线
_USERNAME_RE = re.compile(r"^[A-Za-z0-9_]+$")


class RegisterIn(BaseModel):
    username: str = Field(..., min_length=3, max_length=32)
    password: str = Field(..., min_length=6, max_length=64)
    nickname: str = Field(default="", max_length=32)

    @field_validator("username")
    def _check_username(cls, value: str) -> str:
        if not _USERNAME_RE.match(value):
            raise ValueError("用户名只能包含字母、数字、下划线")
        return value


class LoginIn(BaseModel):
    username: str = Field(..., min_length=1, max_length=32)
    password: str = Field(..., min_length=1, max_length=64)


class PatchMe(BaseModel):
    nickname: str | None = Field(default=None, max_length=32)
    weekly_goal_minutes: int | None = Field(default=None, ge=1, le=10080)


class UserOut(BaseModel):
    id: int
    username: str
    nickname: str
    weekly_goal_minutes: int

    model_config = {"from_attributes": True}


class AuthOut(BaseModel):
    token: str
    user: UserOut
