"""请求与响应的数据模型（Pydantic）。参数校验放在后端，前端校验只能当体验优化。"""
import re
from datetime import date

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


class RecordIn(BaseModel):
    subject: str = Field(..., min_length=1, max_length=32)
    minutes: int = Field(..., ge=1, le=1440)
    study_date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    note: str = Field(default="", max_length=200)

    @field_validator("subject")
    def _check_subject(cls, value: str) -> str:
        # 纯空格的科目要拦下；入库前去掉首尾空白
        if not value.strip():
            raise ValueError("科目不能为空")
        return value.strip()

    @field_validator("study_date")
    def _check_date(cls, value: str) -> str:
        # 正则只保证格式，再解析一次保证是真实日期（如 2026-13-40 会被拒）
        try:
            date.fromisoformat(value)
        except ValueError:
            raise ValueError("日期应为真实存在的 YYYY-MM-DD")
        return value


class GoalIn(BaseModel):
    subject: str = Field(..., min_length=1, max_length=32)
    target_minutes: int = Field(..., ge=1, le=1440)
    target_content: str = Field(default="", max_length=200)

    @field_validator("subject")
    def _check_subject(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("科目不能为空")
        return value.strip()

    @field_validator("target_content")
    def _check_content(cls, value: str) -> str:
        return (value or "").strip()


class GoalOut(BaseModel):
    id: int
    subject: str
    goal_minutes: int
    target_content: str
    week_minutes: int
    goal_rate: int
    goal_gap_minutes: int
    created_at: str

    model_config = {"from_attributes": True}


class GoalOption(BaseModel):
    subject: str


class RecordOut(BaseModel):
    id: int
    subject: str
    minutes: int
    study_date: str
    note: str
    created_at: str

    model_config = {"from_attributes": True}


class RecordList(BaseModel):
    total: int
    items: list[RecordOut]


class ReportOut(BaseModel):
    id: int
    week_start: str
    content: str
    created_at: str

    model_config = {"from_attributes": True}
