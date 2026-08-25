from datetime import datetime
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean, Text
from sqlalchemy.orm import relationship
from app.db.database import Base


class UserModel(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), nullable=False, unique=True, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    role = Column(String(20), nullable=False, default="USER")  # USER / ADMIN
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    owned_clubs = relationship("ClubModel", back_populates="owner")
    joined_clubs = relationship("ClubMemberModel", back_populates="user")
    assigned_activities = relationship("ClubActivityModel", back_populates="assignee")

    # email
    # password_hash
    # full_name
    # role
    # is_active
    # created_at
    # updated_at