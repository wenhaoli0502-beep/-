from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=True)
    email = Column(String, unique=True, index=True, nullable=True)
    hashed_password = Column(String, nullable=False)
    avatar = Column(String, nullable=True)
    bio = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class HistoryRecord(Base):
    __tablename__ = "history_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String, nullable=False)
    sketch_image = Column(Text, nullable=True)
    generated_image = Column(Text, nullable=True)
    style = Column(String, nullable=True, index=True)
    prompt = Column(Text, nullable=True)
    params = Column(Text, nullable=True)
    is_drawing = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)

    user = relationship("User")

    __table_args__ = (
        Index('idx_history_user_date', 'user_id', 'created_at'),
        Index('idx_history_user_style', 'user_id', 'style'),
    )


class GalleryPoem(Base):
    __tablename__ = "gallery_poems"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    author = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    description = Column(Text, nullable=True)
    style = Column(String, nullable=False)
    mood = Column(String, nullable=False)
    curator = Column(String, nullable=True)
    year = Column(String, nullable=True)
    accent = Column(String, nullable=True)
    background = Column(String, nullable=True)
    image_url = Column(String, nullable=True)
    tags = Column(Text, nullable=True)
    likes = Column(Integer, default=0)
    collects = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class LearningPoem(Base):
    __tablename__ = "learning_poems"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    author = Column(String, nullable=False)
    dynasty = Column(String, nullable=True)
    lines = Column(Text, nullable=False)          # JSON array of strings
    translation = Column(Text, nullable=True)     # 阅读提示/意境说明
    analysis = Column(Text, nullable=True)        # JSON array of {term, description}
    imagery_items = Column(Text, nullable=True)   # JSON array of imagery objects
    quiz_question = Column(Text, nullable=True)
    quiz_options = Column(Text, nullable=True)    # JSON array of strings
    correct_answer = Column(String, nullable=True)
    explanation = Column(Text, nullable=True)
    sort_order = Column(Integer, default=0, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Resource(Base):
    __tablename__ = "resources"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    full_description = Column(Text, nullable=True)
    category = Column(String, nullable=False, index=True)
    level = Column(String, nullable=True)         # 入门/进阶/高级
    icon_key = Column(String, nullable=True)      # edit/book/model/chat
    background = Column(String, nullable=True)    # CSS gradient
    tags = Column(Text, nullable=True)            # JSON array
    downloads = Column(Integer, default=0)
    favorites = Column(Integer, default=0)
    content = Column(Text, nullable=True)         # 内容预览文本
    is_free = Column(Boolean, default=True)
    sort_order = Column(Integer, default=0, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
