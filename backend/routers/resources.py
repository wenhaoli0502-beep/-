from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Optional

from database import get_db
from models import Resource
from schemas import Resource as ResourceSchema

router = APIRouter()


@router.get("", response_model=List[ResourceSchema])
async def get_resources(
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Resource)
    if category:
        query = query.filter(Resource.category == category)
    return query.order_by(Resource.sort_order).all()
