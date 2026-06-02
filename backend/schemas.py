from pydantic import BaseModel, field_validator
from typing import List, Optional, Any
from datetime import datetime
import json


# ── Gallery ──

class GalleryPoemBase(BaseModel):
    title: str
    author: str
    content: str
    description: Optional[str] = None
    style: str
    mood: str
    curator: Optional[str] = None
    year: Optional[str] = None
    accent: Optional[str] = None
    background: Optional[str] = None
    image_url: Optional[str] = None
    tags: Optional[List[str]] = None

    @field_validator('tags', mode='before')
    @classmethod
    def parse_tags(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except (json.JSONDecodeError, TypeError):
                return []
        return v

class GalleryPoemCreate(GalleryPoemBase):
    pass

class GalleryPoem(GalleryPoemBase):
    id: int
    likes: int
    collects: int
    created_at: datetime

    class Config:
        from_attributes = True


# ── Learning ──

class LearningPoemBase(BaseModel):
    title: str
    author: str
    dynasty: Optional[str] = None
    lines: List[str]
    translation: Optional[str] = None
    analysis: Optional[List[Any]] = None
    imagery_items: Optional[List[Any]] = None
    quiz_question: Optional[str] = None
    quiz_options: Optional[List[str]] = None
    correct_answer: Optional[str] = None
    explanation: Optional[str] = None
    sort_order: int = 0

    @field_validator('lines', 'analysis', 'imagery_items', 'quiz_options', mode='before')
    @classmethod
    def parse_json_field(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except (json.JSONDecodeError, TypeError):
                return []
        return v

class LearningPoem(LearningPoemBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ── Resources ──

class ResourceBase(BaseModel):
    title: str
    description: str
    full_description: Optional[str] = None
    category: str
    level: Optional[str] = None
    icon_key: Optional[str] = None
    background: Optional[str] = None
    tags: Optional[List[str]] = None
    downloads: int = 0
    favorites: int = 0
    content: Optional[str] = None
    is_free: bool = True
    sort_order: int = 0

    @field_validator('tags', mode='before')
    @classmethod
    def parse_tags(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except (json.JSONDecodeError, TypeError):
                return []
        return v

class Resource(ResourceBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
