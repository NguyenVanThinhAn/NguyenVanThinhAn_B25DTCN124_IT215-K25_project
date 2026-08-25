from fastapi import HTTPException,status
from sqlalchemy.orm import Session, joinedload
from app.models.__init__ import UserModel,ClubModel
from app.schemas.__init__ import CreateClub,UpdateClub
from datetime import datetime
from app.services import security

# from app.services.user import add as user_add


from app.models.club import ClubLogModel

def log_action(db: Session, club_id: int, user_id: int, action: str):
    log = ClubLogModel(club_id=club_id, user_id=user_id, action=action)
    db.add(log)
    db.commit()

def add(db: Session, club_info: CreateClub, current_user: UserModel):
    new_club = ClubModel(
        name=club_info.name,
        description=club_info.description,
        owner_id=current_user.id,
    )

    db.add(new_club)


    try:
        db.commit()
    except:
        db.rollback()
        raise

    db.refresh(new_club)
    log_action(db, new_club.id, current_user.id, "Tạo câu lạc bộ")

    return new_club

from sqlalchemy import or_
from app.models.club_members import ClubMemberModel

def get_current_club(db: Session, current_user: UserModel, keyword: str|None = None):
    query = db.query(ClubModel).outerjoin(
        ClubMemberModel, ClubModel.id == ClubMemberModel.club_id
    ).filter(
        ClubModel.is_deleted == False,
        or_(
            ClubModel.owner_id == current_user.id,
            ClubMemberModel.user_id == current_user.id
        )
    ).distinct()

    if keyword:
        query = query.filter(ClubModel.name.ilike(f"%{keyword}%"))

    return query.all()

def club_info(db: Session, current_user: UserModel, club_id: int):
    club = db.query(ClubModel).filter(ClubModel.id == club_id, ClubModel.is_deleted == False).first()

    if not club:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Không tìm thấy club"
        )

    security.member_or_owner(current_user,club_id)
    

    return club

def rewrite(db: Session, club_id: int, data_in: UpdateClub):
    club = db.query(ClubModel).filter(ClubModel.id == club_id, ClubModel.is_deleted == False).first()


    if not club:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Không tìm thấy club"
        )

    for i,v in data_in.model_dump().items():
        setattr(club,i,v)

    try:
        db.commit()
    except:
        db.rollback()
        raise

    db.refresh(club)

    return club

def update(db: Session, club_id: int, data_in: UpdateClub):
    club = db.query(ClubModel).filter(ClubModel.id == club_id, ClubModel.is_deleted == False).first()


    if not club:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Không tìm thấy club"
        )

    for i,v in data_in.model_dump(exclude_unset=True).items():
        setattr(club,i,v)

    try:
        db.commit()
    except:
        db.rollback()
        raise

    db.refresh(club)

    return club

def delete(db: Session, club_id: int):
    club = db.query(ClubModel).filter(ClubModel.id == club_id, ClubModel.is_deleted == False).first()


    if not club:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Không tìm thấy club"
        )

    club.is_deleted = True

    try:
        db.commit()
    except:
        db.rollback()
        raise

    return True