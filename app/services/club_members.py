from fastapi import HTTPException,status
from sqlalchemy.orm import Session, joinedload
from app.models.__init__ import UserModel,ClubModel,ClubMemberModel
from app.schemas.__init__ import CreateClub,UpdateClub
from datetime import datetime
from app.services import security


def add(db: Session, data_in: ClubMemberModel, club_id: int):
    member = db.query(UserModel).filter(UserModel.id == data_in.user_id).first()
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy member"
        )

    club = db.query(ClubModel).filter(ClubModel.id == club_id).first()

    if not club:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Không tìm thấy club"
        )
    # TODO: VÌ hàm này không cần lọc nên không cần chủ động gọi security, vì vậy ở endpoint phải gọi security

    club_member = ClubMemberModel(
        club_id=club_id,
        user_id=data_in.user_id,
        role=data_in.role,
    )

    db.add(club_member)

    try:
        db.commit()
    except:
        db.rollback()
        raise

    db.refresh(club_member)
    return club_member

def get_club_members(db: Session, club_id: int):
    club = db.query(ClubModel).options(joinedload(ClubModel.members)).filter(ClubModel.id == club_id).first()

    if not club:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Không tìm thấy club"
        )
    # TODO: VÌ hàm này không cần lọc nên không cần chủ động gọi security, vì vậy ở endpoint phải gọi security

    return club.members

def delete_member(db: Session, user_id: int, club_id: int):
    club = db.query(ClubModel).filter(ClubModel.id == club_id).first()
    if club and club.owner_id == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Không thể xóa owner khỏi câu lạc bộ"
        )

    member = db.query(ClubMemberModel).filter(ClubMemberModel.user_id == user_id, ClubMemberModel.club_id == club_id).first()

    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy member trong câu lạc bộ này"
        )

    db.delete(member)

    try:
        db.commit()
    except:
        db.rollback()
        raise

    return True