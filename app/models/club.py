from datetime import datetime
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean, Text
from sqlalchemy.orm import relationship
from app.db.database import Base


class ClubModel(Base):
    __tablename__ = "clubs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    owner = relationship("UserModel", back_populates="owned_clubs")
    members = relationship("ClubMemberModel", back_populates="club", cascade="all, delete-orphan")
    activities = relationship("ClubActivityModel", back_populates="club", cascade="all, delete-orphan")

    # name
    # description
    # owner_id
    # created_at
    # updated_at