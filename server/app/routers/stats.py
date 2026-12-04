"""统计聚合：总览指标、按科目汇总、近 14 天每日专注时长。

聚合放在后端做，小程序只负责展示；这对应要求 R3（数据来自后端而非写死）。
当前用户量级很小，用 Python 循环汇总最直观，答辩时也好逐行讲。
"""
from datetime import date, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Record, SubjectGoal, User
from ..security import get_current_user

router = APIRouter(prefix="/api/stats", tags=["stats"])

DAILY_RANGE = 14  # 图表展示最近 14 天


@router.get("/summary")
def summary(
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    records = db.query(Record).filter(Record.user_id == current.id).all()
    goals = db.query(SubjectGoal).filter(SubjectGoal.user_id == current.id).all()
    goal_map = {goal.subject: goal for goal in goals}

    # 本周周一起的实际时长，用于和单科周目标对比；现有总览和科目累计仍保留全量统计
    week_start = (date.today() - timedelta(days=date.today().weekday())).isoformat()
    week_rows = (
        db.query(Record.subject, Record.minutes)
        .filter(Record.user_id == current.id, Record.study_date >= week_start)
        .all()
    )
    week_map: dict[str, int] = {}
    for subject, minutes in week_rows:
        week_map[subject] = week_map.get(subject, 0) + minutes

    # 总览：总时长（分钟）、记录条数、有打卡的天数
    total_minutes = sum(r.minutes for r in records)
    total_records = len(records)
    active_days = len({r.study_date for r in records})

    # 按科目汇总：同一名科目的时长和条数累加
    subject_agg: dict[str, dict] = {}
    for r in records:
        item = subject_agg.setdefault(
            r.subject, {"subject": r.subject, "minutes": 0, "count": 0}
        )
        item["minutes"] += r.minutes
        item["count"] += 1

    # 只设了目标但本周还没打卡的科目，也要出现在科目列表里，进度显示为 0
    for subject in goal_map:
        if subject not in subject_agg:
            subject_agg[subject] = {"subject": subject, "minutes": 0, "count": 0}

    by_subject = sorted(subject_agg.values(), key=lambda x: -x["minutes"])

    for item in by_subject:
        goal = goal_map.get(item["subject"])
        week_minutes = week_map.get(item["subject"], 0)
        item["week_minutes"] = week_minutes
        if goal:
            goal_rate = round(week_minutes / goal.target_minutes * 100)
            item["goal_minutes"] = goal.target_minutes
            item["target_content"] = goal.target_content
            item["goal_rate"] = goal_rate
            item["goal_gap_minutes"] = max(0, goal.target_minutes - week_minutes)
        else:
            item["goal_minutes"] = None
            item["target_content"] = ""
            item["goal_rate"] = None
            item["goal_gap_minutes"] = None

    # 近 14 天每天的时长：先把日期骨架补全（没打卡的天补 0），再累加记录
    today = date.today()
    by_days: list[dict] = []
    day_map: dict[str, dict] = {}
    for i in range(DAILY_RANGE - 1, -1, -1):
        day = (today - timedelta(days=i)).isoformat()
        entry = {"date": day, "minutes": 0}
        by_days.append(entry)
        day_map[day] = entry
    for r in records:
        if r.study_date in day_map:
            day_map[r.study_date]["minutes"] += r.minutes

    return {
        "total_minutes": total_minutes,
        "total_records": total_records,
        "active_days": active_days,
        "by_subject": by_subject,
        "by_days": by_days,
    }
