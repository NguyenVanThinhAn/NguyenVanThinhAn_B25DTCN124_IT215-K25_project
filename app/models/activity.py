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