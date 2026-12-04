"""单科周目标接口：目标分钟数必填，章节/内容目标选填，数据按当前用户隔离。"""
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Record, SubjectGoal, User
from ..schemas import GoalIn, GoalOut
from ..security import get_current_user

router = APIRouter(prefix="/api/goals", tags=["goals"])


def _monday() -> str:
    """本周周一的 YYYY-MM-DD，和周报统计周期保持一致。"""
    today = date.today()
    return (today - timedelta(days=today.weekday())).isoformat()


def _actual_map(db: Session, user_id: int) -> dict[str, int]:
    """汇总本周每个科目的实际专注分钟数。"""
    rows = (
        db.query(Record.subject, Record.minutes)
        .filter(Record.user_id == user_id, Record.study_date >= _monday())
        .all()
    )
    agg: dict[str, int] = {}
    for subject, minutes in rows:
        agg[subject] = agg.get(subject, 0) + minutes
    return agg


def _to_out(goal: SubjectGoal, actual: int) -> GoalOut:
    rate = round(actual / goal.target_minutes * 100) if goal.target_minutes else 0
    gap = max(0, goal.target_minutes - actual)
    return GoalOut(
        id=goal.id,
        subject=goal.subject,
        goal_minutes=goal.target_minutes,
        target_content=goal.target_content,
        week_minutes=actual,
        goal_rate=rate,
        goal_gap_minutes=gap,
        created_at=goal.created_at,
    )


@router.get("/options")
def goal_options(
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """返回已有打卡科目和已设目标科目，供前端选择；也允许手动新增。"""
    record_subjects = [
        row[0]
        for row in db.query(Record.subject)
        .filter(Record.user_id == current.id)
        .distinct()
        .all()
    ]
    goal_subjects = [
        g.subject
        for g in db.query(SubjectGoal.subject)
        .filter(SubjectGoal.user_id == current.id)
        .all()
    ]
    subjects = sorted(set(record_subjects + goal_subjects))
    return {"items": [{"subject": subject} for subject in subjects]}


@router.get("", response_model=dict)
def list_goals(
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    goals = (
        db.query(SubjectGoal)
        .filter(SubjectGoal.user_id == current.id)
        .order_by(SubjectGoal.subject)
        .all()
    )
    actual = _actual_map(db, current.id)
    return {"items": [_to_out(goal, actual.get(goal.subject, 0)) for goal in goals]}


@router.post("", response_model=GoalOut, status_code=201)
def create_goal(
    body: GoalIn,
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing = (
        db.query(SubjectGoal)
        .filter(SubjectGoal.user_id == current.id, SubjectGoal.subject == body.subject)
        .first()
    )
    if existing:
        raise HTTPException(status_code=409, detail="该科目已设置周目标")

    goal = SubjectGoal(
        user_id=current.id,
        subject=body.subject,
        target_minutes=body.target_minutes,
        target_content=body.target_content,
    )
    db.add(goal)
    db.commit()
    db.refresh(goal)
    return _to_out(goal, 0)


@router.put("/{goal_id}", response_model=GoalOut)
def update_goal(
    goal_id: int,
    body: GoalIn,
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    goal = db.get(SubjectGoal, goal_id)
    if goal is None or goal.user_id != current.id:
        raise HTTPException(status_code=404, detail="目标不存在或无权修改")

    duplicate = (
        db.query(SubjectGoal)
        .filter(
            SubjectGoal.user_id == current.id,
            SubjectGoal.subject == body.subject,
            SubjectGoal.id != goal.id,
        )
        .first()
    )
    if duplicate:
        raise HTTPException(status_code=409, detail="该科目已设置周目标")

    goal.subject = body.subject
    goal.target_minutes = body.target_minutes
    goal.target_content = body.target_content
    db.commit()
    db.refresh(goal)

    actual = _actual_map(db, current.id).get(goal.subject, 0)
    return _to_out(goal, actual)


@router.delete("/{goal_id}", status_code=204)
def delete_goal(
    goal_id: int,
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    goal = db.get(SubjectGoal, goal_id)
    if goal is None or goal.user_id != current.id:
        raise HTTPException(status_code=404, detail="目标不存在或无权删除")
    db.delete(goal)
    db.commit()
