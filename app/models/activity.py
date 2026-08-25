from datetime import datetime
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean, Text
from sqlalchemy.orm import relationship
from app.db.database import Base


class ClubActivityModel(Base):
    __tablename__ = "club_activities"

    id = Column(Integer, primary_key=True, autoincrement=True)
    club_id = Column(Integer, ForeignKey("clubs.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    due_date = Column(DateTime, nullable=True)
    priority = Column(String(20), nullable=False, default="MEDIUM")  # LOW / MEDIUM / HIGH
    status = Column(String(20), nullable=False, default="TODO")  # TODO / IN_PROGRESS / DONE
    assignee_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    club = relationship("ClubModel", back_populates="activities")
    assignee = relationship("UserModel", back_populates="assigned_activities")
    comments = relationship("ActivityCommentModel", back_populates="activity", cascade="all, delete-orphan")
    attachments = relationship("ActivityAttachmentModel", back_populates="activity", cascade="all, delete-orphan")

class ActivityCommentModel(Base):
    __tablename__ = "activity_comments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    activity_id = Column(Integer, ForeignKey("club_activities.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    activity = relationship("ClubActivityModel", back_populates="comments")
    user = relationship("UserModel")

class ActivityAttachmentModel(Base):
    __tablename__ = "activity_attachments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    activity_id = Column(Integer, ForeignKey("club_activities.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    file_name = Column(String(255), nullable=False)
    file_url = Column(String(500), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    activity = relationship("ClubActivityModel", back_populates="attachments")
    user = relationship("UserModel")