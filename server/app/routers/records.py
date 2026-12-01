"""专注记录接口：新增、列表（筛选/分页）、删除。所有数据按当前登录用户隔离。"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Record, User
from ..schemas import RecordIn, RecordList, RecordOut
from ..security import get_current_user

router = APIRouter(prefix="/api/records", tags=["records"])

PAGE_SIZE = 20


@router.post("", response_model=RecordOut, status_code=201)
def create_record(
    body: RecordIn,
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = Record(user_id=current.id, **body.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return RecordOut.model_validate(record)


@router.get("", response_model=RecordList)
def list_records(
    subject: str | None = Query(default=None, description="按科目精确筛选"),
    from_date: str | None = Query(default=None, alias="from", description="起始日期 YYYY-MM-DD"),
    to_date: str | None = Query(default=None, alias="to", description="结束日期 YYYY-MM-DD"),
    page: int = Query(default=1, ge=1),
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Record).filter(Record.user_id == current.id)

    if subject:
        query = query.filter(Record.subject == subject)
    if from_date:
        query = query.filter(Record.study_date >= from_date)
    if to_date:
        query = query.filter(Record.study_date <= to_date)

    total = query.count()
    items = (
        query.order_by(Record.study_date.desc(), Record.id.desc())
        .offset((page - 1) * PAGE_SIZE)
        .limit(PAGE_SIZE)
        .all()
    )
    return RecordList(
        total=total,
        items=[RecordOut.model_validate(item) for item in items],
    )


@router.delete("/{record_id}", status_code=204)
def delete_record(
    record_id: int,
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = db.get(Record, record_id)
    # 不存在或不属于当前用户，都统一按 404 处理，避免暴露别人的记录是否存在
    if record is None or record.user_id != current.id:
        raise HTTPException(status_code=404, detail="记录不存在或无权删除")
    db.delete(record)
    db.commit()
