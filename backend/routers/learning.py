from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import LearningPoem
from schemas import LearningPoem as LearningPoemSchema

router = APIRouter()


@router.get("/poems", response_model=List[LearningPoemSchema])
async def get_learning_poems(db: Session = Depends(get_db)):
    return db.query(LearningPoem).order_by(LearningPoem.sort_order).all()


@router.get("/poems/{poem_id}", response_model=LearningPoemSchema)
async def get_learning_poem(poem_id: int, db: Session = Depends(get_db)):
    poem = db.query(LearningPoem).filter(LearningPoem.id == poem_id).first()
    if poem is None:
        raise HTTPException(status_code=404, detail="学习诗词不存在")
    return poem
