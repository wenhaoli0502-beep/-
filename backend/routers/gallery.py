from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session
from typing import List, Optional
import time

from database import get_db
from models import GalleryPoem
from schemas import GalleryPoem as GalleryPoemSchema

router = APIRouter()

# IP + poem_id → timestamp，30 分钟内同一 IP 只计一次
_like_log: dict[str, float] = {}
_collect_log: dict[str, float] = {}
_LOG_TTL = 1800  # 30 分钟


def _can_act(log: dict, key: str) -> bool:
    now = time.time()
    last = log.get(key, 0)
    if now - last < _LOG_TTL:
        return False
    log[key] = now
    # 简单清理过期条目，避免内存无限增长
    if len(log) > 10000:
        expired = [k for k, v in log.items() if now - v >= _LOG_TTL]
        for k in expired:
            del log[k]
    return True


@router.get("/poems", response_model=List[GalleryPoemSchema])
async def read_gallery_poems(
    skip: int = 0,
    limit: int = 100,
    author: Optional[str] = None,
    style: Optional[str] = None,
    mood: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(GalleryPoem)
    if author:
        query = query.filter(GalleryPoem.author == author)
    if style:
        query = query.filter(GalleryPoem.style == style)
    if mood:
        query = query.filter(GalleryPoem.mood == mood)
    if search:
        query = query.filter(
            (GalleryPoem.title.contains(search)) |
            (GalleryPoem.content.contains(search)) |
            (GalleryPoem.author.contains(search))
        )
    return query.order_by(GalleryPoem.id).offset(skip).limit(limit).all()


@router.get("/poems/{poem_id}", response_model=GalleryPoemSchema)
async def read_gallery_poem(poem_id: int, db: Session = Depends(get_db)):
    poem = db.query(GalleryPoem).filter(GalleryPoem.id == poem_id).first()
    if poem is None:
        raise HTTPException(status_code=404, detail="诗词不存在")
    return poem


@router.post("/poems/{poem_id}/like")
async def like_gallery_poem(poem_id: int, request: Request, db: Session = Depends(get_db)):
    poem = db.query(GalleryPoem).filter(GalleryPoem.id == poem_id).first()
    if poem is None:
        raise HTTPException(status_code=404, detail="诗词不存在")
    key = f"{request.client.host}:{poem_id}"
    if _can_act(_like_log, key):
        poem.likes += 1
        db.commit()
    return {"likes": poem.likes}


@router.post("/poems/{poem_id}/collect")
async def collect_gallery_poem(poem_id: int, request: Request, db: Session = Depends(get_db)):
    poem = db.query(GalleryPoem).filter(GalleryPoem.id == poem_id).first()
    if poem is None:
        raise HTTPException(status_code=404, detail="诗词不存在")
    key = f"{request.client.host}:{poem_id}"
    if _can_act(_collect_log, key):
        poem.collects += 1
        db.commit()
    return {"collects": poem.collects}


@router.get("/stats")
async def get_gallery_stats(db: Session = Depends(get_db)):
    total_poems = db.query(GalleryPoem).count()
    authors = db.query(GalleryPoem.author).distinct().count()
    total_likes = sum(r[0] for r in db.query(GalleryPoem.likes).all())
    return {"total_poems": total_poems, "authors": authors, "total_likes": total_likes}
