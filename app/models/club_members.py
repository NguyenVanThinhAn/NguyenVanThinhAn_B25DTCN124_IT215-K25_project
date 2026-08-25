from datetime import datetime
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean, Text
from sqlalchemy.orm import relationship
from app.db.database import Base

class ClubMemberModel(Base):
    __tablename__ = "club_members"

    club_id = Column(Integer, ForeignKey("clubs.id"), primary_key=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True, nullable=False)
    role = Column(String(20), nullable=False, default="MEMBER")  # OWNER / MEMBER
    joined_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Relationships
    user = relationship("UserModel", back_populates="joined_clubs")
    club = relationship("ClubModel", back_populates="members")