"""AI 周报接口：生成本周周报并落库，读取最近一次周报。"""
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..llm import LLMError, call_weekly_review
from ..models import Record, Report, SubjectGoal, User, now_iso
from ..schemas import ReportOut
from ..security import get_current_user

router = APIRouter(prefix="/api/reports", tags=["reports"])


def _monday_of(today: date) -> str:
    """返回本周周一的 YYYY-MM-DD（weekday() 周一为 0）。"""
    return (today - timedelta(days=today.weekday())).isoformat()


@router.post("/generate", response_model=ReportOut)
def generate_report(
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    monday = _monday_of(date.today())
    records = (
        db.query(Record)
        .filter(Record.user_id == current.id, Record.study_date >= monday)
        .order_by(Record.study_date, Record.id)
        .all()
    )
    if not records:
        raise HTTPException(status_code=400, detail="本周还没有打卡记录，先去打卡再来生成周报")

    goals = (
        db.query(SubjectGoal)
        .filter(SubjectGoal.user_id == current.id)
        .all()
    )

    payload = {
        "week_start": monday,
        "total_minutes": sum(r.minutes for r in records),
        "record_count": len(records),
        "records": [
            {
                "date": r.study_date,
                "subject": r.subject,
                "minutes": r.minutes,
                "note": r.note,
            }
            for r in records
        ],
        "goals": [
            {
                "subject": g.subject,
                "target_minutes": g.target_minutes,
                "target_content": g.target_content,
            }
            for g in goals
        ],
    }

    try:
        content = call_weekly_review(payload)
    except LLMError as exc:
        # 大模型不可用时不写库，前端拿到 502 后走降级提示
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    # 同一周重复生成：覆盖本周已有周报，而不是再存一条
    report = (
        db.query(Report)
        .filter(Report.user_id == current.id, Report.week_start == monday)
        .first()
    )
    if report:
        report.content = content
        report.created_at = now_iso()
    else:
        report = Report(user_id=current.id, week_start=monday, content=content)
        db.add(report)
    db.commit()
    db.refresh(report)
    return ReportOut.model_validate(report)


@router.get("/latest", response_model=ReportOut | None)
def latest_report(
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = (
        db.query(Report)
        .filter(Report.user_id == current.id)
        .order_by(Report.created_at.desc())
        .first()
    )
    if report is None:
        return None
    return ReportOut.model_validate(report)
