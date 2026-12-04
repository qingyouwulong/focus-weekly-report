"""数据表模型：3 张表，与开发文档第 5 节数据库设计一一对应。"""
from datetime import datetime, timezone

from sqlalchemy import ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


def now_iso() -> str:
    """统一用 UTC 的 ISO 字符串存时间，避免跨时区排序错乱。"""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class User(Base):
    """用户表。password_hash 存的是 bcrypt 加盐哈希，绝不存明文。"""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    nickname: Mapped[str] = mapped_column(String(32), nullable=False, default="")
    # 每周目标分钟数，默认 600（10 小时）
    weekly_goal_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=600)
    created_at: Mapped[str] = mapped_column(String(32), nullable=False, default=now_iso)


class Record(Base):
    """专注记录表。一个用户可以有多条记录（一对多，靠 user_id 外键关联）。"""

    __tablename__ = "records"
    __table_args__ = (
        # 复合索引：统计页按"某用户的某个时间段"查询，这个索引直接吃满
        Index("ix_records_user_date", "user_id", "study_date"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    subject: Mapped[str] = mapped_column(String(32), nullable=False)
    minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    study_date: Mapped[str] = mapped_column(String(10), nullable=False)  # YYYY-MM-DD
    note: Mapped[str] = mapped_column(String(200), nullable=False, default="")
    created_at: Mapped[str] = mapped_column(String(32), nullable=False, default=now_iso)


class SubjectGoal(Base):
    """单科周目标：每科目标分钟数必填，章节/内容目标选填。"""

    __tablename__ = "subject_goals"
    __table_args__ = (
        Index("ix_goals_user_subject", "user_id", "subject", unique=True),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    subject: Mapped[str] = mapped_column(String(32), nullable=False)
    target_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    target_content: Mapped[str] = mapped_column(String(200), nullable=False, default="")
    created_at: Mapped[str] = mapped_column(String(32), nullable=False, default=now_iso)


class Report(Base):
    """AI 周报表。存生成结果而不是每次重新调大模型，省钱也能回看历史（F7）。"""

    __tablename__ = "reports"
    __table_args__ = (
        Index("ix_reports_user_week", "user_id", "week_start"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    week_start: Mapped[str] = mapped_column(String(10), nullable=False)  # 该周周一
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[str] = mapped_column(String(32), nullable=False, default=now_iso)
