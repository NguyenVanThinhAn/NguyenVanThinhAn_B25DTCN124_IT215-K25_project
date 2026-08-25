from fastapi import HTTPException,status
from sqlalchemy.orm import Session, joinedload
from app.models.__init__ import UserModel,ClubModel
from app.schemas.__init__ import CreateClub,UpdateClub
from datetime import datetime
from app.services import security

# from app.services.user import add as user_add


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


    return new_club

def get_current_club(db: Session, current_user: UserModel, keyword: str|None = None):
    clubs_list = None

    result = []
    if not keyword:
        clubs_list = db.query(ClubModel).filter(ClubModel.owner_id == current_user.id).all()
    else:
        clubs_list = db.query(ClubModel).filter(ClubModel.owner_id == current_user.id,ClubModel.name.ilike(f"%{keyword}%")).all()

    for club in clubs_list:
        if club.owner_id == current_user.id:
            result.append(club)
        else:
            if security.is_member(current_user,club.id):
                result.append(club)

    return result

def club_info(db: Session, current_user: UserModel, club_id: int):
    club = db.query(ClubModel).filter(ClubModel.id == club_id).first()

    if not club:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Không tìm thấy club"
        )

    security.member_or_owner(current_user,club_id)
    

    return club

def rewrite(db: Session, club_id: int, data_in: UpdateClub):
    club = db.query(ClubModel).filter(ClubModel.id == club_id).first()

    # TODO: VÌ hàm này không cần lọc nên không cần chủ động gọi security, vì vậy ở endpoint phải gọi security

    if not club:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Không tìm thấy club"
        )

    print(data_in.model_dump())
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
    club = db.query(ClubModel).filter(ClubModel.id == club_id).first()

    # TODO: VÌ hàm này không cần lọc nên không cần chủ động gọi security, vì vậy ở endpoint phải gọi security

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
    club = db.query(ClubModel).filter(ClubModel.id == club_id).first()

    # TODO: VÌ hàm này không cần lọc nên không cần chủ động gọi security, vì vậy ở endpoint phải gọi security

    if not club:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Không tìm thấy club"
        )

    db.delete(club)

    try:
        db.commit()
    except:
        db.rollback()
        raise

    return True