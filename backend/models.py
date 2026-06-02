from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from sqlalchemy.sql import func
from database import Base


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
