from pydantic import BaseModel, field_validator
from typing import List, Optional, Any
from datetime import datetime
import json

class SendCodeRequest(BaseModel):
    phone: str

class SendCodeResponse(BaseModel):
    success: bool
    message: str

class PhoneLogin(BaseModel):
    phone: str
    code: str

class PhoneRegister(BaseModel):
    phone: str
    code: str
    username: Optional[str] = None

class UserBase(BaseModel):
    username: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None

class User(UserBase):
    id: int
    avatar: Optional[str] = None
    bio: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class UserAvatarUpdate(BaseModel):
    avatar: Optional[str] = None

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None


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


# ── History ──

class HistoryRecordBase(BaseModel):
    title: str
    sketch_image: Optional[str] = None
    generated_image: Optional[str] = None
    style: Optional[str] = None
    prompt: Optional[str] = None
    params: Optional[str] = None
    is_drawing: bool = True

class HistoryRecordCreate(HistoryRecordBase):
    pass

class HistoryRecord(HistoryRecordBase):
    id: int
    user_id: int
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
