from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime, date

from database import get_db
from models import HistoryRecord, User
from schemas import HistoryRecordCreate, HistoryRecord as HistoryRecordSchema
from security import get_current_active_user

router = APIRouter(prefix="/api/history", tags=["历史记录"])

@router.post("", response_model=HistoryRecordSchema, status_code=status.HTTP_201_CREATED)
async def create_history_record(
    record: HistoryRecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """创建新的历史记录"""
    db_record = HistoryRecord(
        user_id=current_user.id,
        title=record.title,
        sketch_image=record.sketch_image,
        generated_image=record.generated_image,
        style=record.style,
        prompt=record.prompt,
        params=record.params,
        is_drawing=record.is_drawing
    )
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record

@router.get("", response_model=List[HistoryRecordSchema])
async def get_history_records(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    style: Optional[str] = None,
    keyword: Optional[str] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取用户的历史记录，支持筛选"""
    query = db.query(HistoryRecord).filter(HistoryRecord.user_id == current_user.id)

    if style:
        query = query.filter(HistoryRecord.style == style)

    if keyword:
        like_pattern = f"%{keyword}%"
        query = query.filter(
            (HistoryRecord.title.like(like_pattern)) |
            (HistoryRecord.prompt.like(like_pattern))
        )

    if date_from:
        query = query.filter(HistoryRecord.created_at >= date_from)

    if date_to:
        query = query.filter(HistoryRecord.created_at <= date_to)

    records = query.order_by(HistoryRecord.created_at.desc()).offset(skip).limit(limit).all()
    return records

@router.get("/{record_id}", response_model=HistoryRecordSchema)
async def get_history_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取单个历史记录详情"""
    record = db.query(HistoryRecord).filter(
        HistoryRecord.id == record_id,
        HistoryRecord.user_id == current_user.id
    ).first()
    
    if not record:
        raise HTTPException(status_code=404, detail="历史记录不存在")
    
    return record

@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_history_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """删除历史记录"""
    record = db.query(HistoryRecord).filter(
        HistoryRecord.id == record_id,
        HistoryRecord.user_id == current_user.id
    ).first()
    
    if not record:
        raise HTTPException(status_code=404, detail="历史记录不存在")
    
    db.delete(record)
    db.commit()

@router.get("/statistics/summary")
async def get_history_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取历史记录统计信息"""
    total = db.query(HistoryRecord).filter(HistoryRecord.user_id == current_user.id).count()
    
    # 按风格统计
    style_counts = db.query(
        HistoryRecord.style,
        func.count(HistoryRecord.id)
    ).filter(
        HistoryRecord.user_id == current_user.id,
        HistoryRecord.style.isnot(None)
    ).group_by(HistoryRecord.style).all()

    styles = {style: count for style, count in style_counts}

    # 按日期统计（最近30天）
    from datetime import timedelta
    thirty_days_ago = datetime.now() - timedelta(days=30)

    daily_counts = db.query(
        func.date(HistoryRecord.created_at),
        func.count(HistoryRecord.id)
    ).filter(
        HistoryRecord.user_id == current_user.id,
        HistoryRecord.created_at >= thirty_days_ago
    ).group_by(func.date(HistoryRecord.created_at)).all()
    
    daily = {str(d): c for d, c in daily_counts}
    
    return {
        "total_records": total,
        "style_distribution": styles,
        "recent_activity": daily
    }